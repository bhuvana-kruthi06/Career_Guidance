package edu.careerguidance.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.net.URI;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientResponseException;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.util.UriComponentsBuilder;

/** Searches Jooble first and keeps Adzuna as a configured fallback. Keys stay server-side. */
@Service
public class LiveJobSearchService {
    private final String joobleKey;
    private final String joobleDefaultLocation;
    private final String adzunaAppId;
    private final String adzunaAppKey;
    private final String adzunaCountry;
    private final RestClient client;
    private final ObjectMapper json;
    private volatile CachedRemotiveFeed cachedRemotiveFeed;
    private record CachedRemotiveFeed(Instant fetchedAt, List<JsonNode> jobs) {}

    public LiveJobSearchService(ObjectMapper json,
            @Value("${career-guidance.jobs.jooble-api-key:}") String joobleKey,
            @Value("${career-guidance.jobs.jooble-default-location:India}") String joobleDefaultLocation,
            @Value("${career-guidance.jobs.adzuna-app-id:}") String adzunaAppId,
            @Value("${career-guidance.jobs.adzuna-app-key:}") String adzunaAppKey,
            @Value("${career-guidance.jobs.adzuna-country:in}") String adzunaCountry) {
        this.json = json;
        this.joobleKey = clean(joobleKey);
        this.joobleDefaultLocation = joobleDefaultLocation == null || joobleDefaultLocation.isBlank()
                ? "India" : joobleDefaultLocation.trim();
        this.adzunaAppId = clean(adzunaAppId);
        this.adzunaAppKey = clean(adzunaAppKey);
        this.adzunaCountry = adzunaCountry != null && adzunaCountry.matches("[a-z]{2}")
                ? adzunaCountry.toLowerCase(Locale.ROOT) : "in";
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(Duration.ofSeconds(5));
        factory.setReadTimeout(Duration.ofSeconds(12));
        this.client = RestClient.builder().requestFactory(factory).build();
    }

    private static String clean(String value) { return value == null ? "" : value.trim(); }

    private boolean joobleConfigured() { return isRealCredential(joobleKey); }
    private boolean adzunaConfigured() { return isRealCredential(adzunaAppId) && isRealCredential(adzunaAppKey); }

    private static boolean isRealCredential(String value) {
        if (value == null || value.isBlank()) return false;
        String normalized = value.toLowerCase(Locale.ROOT);
        return !normalized.contains("your_app") && !normalized.contains("your-app")
                && !normalized.contains("replace") && !normalized.contains("placeholder")
                && !normalized.contains("insert_") && !normalized.startsWith("<");
    }

    public Map<String, Object> search(String role, String location, List<String> skills) {
        String providerIssue = "";
        if (joobleConfigured()) {
            try { return searchJooble(role, location, skills); }
            catch (ResponseStatusException ex) { providerIssue = "Jooble is unavailable: " + ex.getReason(); }
        }
        if (adzunaConfigured()) {
            try { return searchAdzuna(role, location, skills); }
            catch (ResponseStatusException ex) { providerIssue = providerIssue.isBlank()
                    ? "Adzuna is unavailable: " + ex.getReason()
                    : providerIssue + " Adzuna is also unavailable: " + ex.getReason(); }
        }
        return searchRemotive(role, skills, providerIssue);
    }

    /** Last-resort, no-key source. Fetch at most once per 8 hours and filter locally. */
    private Map<String, Object> searchRemotive(String role, List<String> skills, String providerIssue) {
        try {
            CachedRemotiveFeed feed = getRemotiveFeed();
            List<String> roleTerms = java.util.Arrays.stream(role.toLowerCase(Locale.ROOT).split("[^a-z0-9+#.]+"))
                    .filter(term -> term.length() > 2).distinct().toList();
            List<ScoredRemotiveJob> matches = new ArrayList<>();
            for (JsonNode item : feed.jobs()) {
                String title = item.path("title").asText("");
                String description = plainText(item.path("description").asText(""));
                String titleText = title.toLowerCase(Locale.ROOT);
                String content = (title + " " + description).toLowerCase(Locale.ROOT);
                int score = (int) roleTerms.stream().filter(titleText::contains).count() * 3
                        + (int) roleTerms.stream().filter(term -> !titleText.contains(term) && content.contains(term)).count();
                if (score == 0) continue;
                String link = item.path("url").asText("");
                if (!(link.startsWith("https://") || link.startsWith("http://"))) continue;
                List<String> matchedSkills = skills.stream().filter(skill -> !skill.isBlank()
                        && content.contains(skill.toLowerCase(Locale.ROOT))).distinct().limit(8).toList();
                Map<String, Object> job = new LinkedHashMap<>();
                job.put("id", item.path("id").asText("")); job.put("title", title);
                job.put("company", item.path("company_name").asText("Employer not listed"));
                job.put("location", item.path("candidate_required_location").asText("Remote"));
                job.put("description", description.length() > 700 ? description.substring(0, 700) + "…" : description);
                job.put("url", link); job.put("salaryMin", null); job.put("salaryMax", null);
                job.put("salaryText", item.path("salary").asText(""));
                job.put("created", item.path("publication_date").asText(""));
                job.put("contractType", item.path("job_type").asText(""));
                job.put("matchedSkills", matchedSkills); job.put("source", "Remotive"); job.put("provider", "Remotive");
                matches.add(new ScoredRemotiveJob(score, job));
            }
            List<Map<String, Object>> items = matches.stream().sorted(Comparator.comparingInt(ScoredRemotiveJob::score).reversed())
                    .limit(20).map(ScoredRemotiveJob::job).toList();
            String notice = providerIssue.isBlank()
                    ? "Showing remote listings from Remotive. Its public feed may be delayed by up to 24 hours."
                    : providerIssue + " Showing remote listings from Remotive instead; its public feed may be delayed by up to 24 hours.";
            return Map.of("configured", true, "provider", "Remotive", "role", role,
                    "location", "Remote", "items", items, "total", items.size(), "notice", notice);
        } catch (Exception ex) {
            throw new ResponseStatusException(HttpStatus.BAD_GATEWAY,
                    "Live job providers are unavailable. Jooble or Adzuna may need valid API credentials; the remote fallback could not be reached.");
        }
    }

    private record ScoredRemotiveJob(int score, Map<String, Object> job) {}

    private CachedRemotiveFeed getRemotiveFeed() throws Exception {
        CachedRemotiveFeed current = cachedRemotiveFeed;
        Instant now = Instant.now();
        if (current != null && current.fetchedAt().plus(Duration.ofHours(8)).isAfter(now)) return current;
        synchronized (this) {
            current = cachedRemotiveFeed;
            now = Instant.now();
            if (current != null && current.fetchedAt().plus(Duration.ofHours(8)).isAfter(now)) return current;
            URI uri = UriComponentsBuilder.fromHttpUrl("https://remotive.com/api/remote-jobs")
                    .queryParam("limit", 1000).build().encode().toUri();
            String raw = client.get().uri(uri).retrieve().body(String.class);
            JsonNode jobs = json.readTree(raw).path("jobs");
            if (!jobs.isArray()) throw new IllegalStateException("Unexpected remote jobs response");
            List<JsonNode> values = new ArrayList<>(); jobs.forEach(values::add);
            cachedRemotiveFeed = new CachedRemotiveFeed(now, List.copyOf(values));
            return cachedRemotiveFeed;
        }
    }

    private static String plainText(String html) {
        return html.replaceAll("(?is)<(script|style)[^>]*>.*?</\\1>", " ")
                .replaceAll("(?s)<[^>]+>", " ").replace("&nbsp;", " ").replace("&amp;", "&")
                .replaceAll("\\s+", " ").trim();
    }

    private Map<String, Object> searchJooble(String role, String location, List<String> skills) {
        try {
            URI uri = UriComponentsBuilder.fromHttpUrl("https://jooble.org/api")
                    .pathSegment(joobleKey).build().encode().toUri();
            String effectiveLocation = location == null || location.isBlank() ? joobleDefaultLocation : location.trim();
            String raw = client.post().uri(uri).contentType(MediaType.APPLICATION_JSON)
                    .body(Map.of("keywords", role, "location", effectiveLocation, "page", "1"))
                    .retrieve().body(String.class);
            JsonNode root = json.readTree(raw);
            JsonNode jobs = root.path("jobs");
            List<Map<String, Object>> items = new ArrayList<>();
            if (jobs.isArray()) for (JsonNode item : jobs) {
                String title = item.path("title").asText("");
                String link = item.path("link").asText("");
                if (title.isBlank() || !(link.startsWith("https://") || link.startsWith("http://"))) continue;
                String description = item.path("snippet").asText("");
                String content = (title + " " + description).toLowerCase(Locale.ROOT);
                List<String> matchedSkills = skills.stream()
                        .filter(skill -> !skill.isBlank() && content.contains(skill.toLowerCase(Locale.ROOT)))
                        .distinct().limit(8).toList();
                Map<String, Object> job = new LinkedHashMap<>();
                job.put("id", item.path("id").asText(""));
                job.put("title", title);
                job.put("company", item.path("company").asText("Employer not listed"));
                job.put("location", item.path("location").asText(""));
                job.put("description", description);
                job.put("url", link);
                job.put("salaryMin", null);
                job.put("salaryMax", null);
                job.put("salaryText", item.path("salary").asText(""));
                job.put("created", item.path("updated").asText(""));
                job.put("contractType", item.path("type").asText(""));
                job.put("matchedSkills", matchedSkills);
                job.put("source", item.path("source").asText("Jooble"));
                job.put("provider", "Jooble");
                items.add(job);
            }
            return Map.of("configured", true, "provider", "Jooble", "role", role,
                    "location", effectiveLocation, "items", items,
                    "total", root.path("totalCount").asInt(items.size()));
        } catch (RestClientResponseException ex) {
            String message = switch (ex.getStatusCode().value()) {
                case 401, 403 -> "Jooble rejected the API key. Confirm JOOBLE_API_KEY contains the active API key from the Jooble API email; country-specific settings are not required.";
                case 404 -> "Jooble could not find that API endpoint. Check the API key and retry.";
                case 429 -> "Jooble search is rate-limited. Wait before trying again.";
                default -> "Jooble could not complete the job search (HTTP " + ex.getStatusCode().value() + "). Please retry shortly.";
            };
            throw new ResponseStatusException(HttpStatus.BAD_GATEWAY, message);
        } catch (Exception ex) {
            throw new ResponseStatusException(HttpStatus.BAD_GATEWAY,
                    "Jooble could not return job results right now. Check the API key and network connection.");
        }
    }

    private Map<String, Object> searchAdzuna(String role, String location, List<String> skills) {
        try {
            String url = "https://api.adzuna.com/v1/api/jobs/" + adzunaCountry + "/search/1";
            URI uri = UriComponentsBuilder.fromHttpUrl(url)
                    .queryParam("app_id", adzunaAppId).queryParam("app_key", adzunaAppKey)
                    .queryParam("results_per_page", 20).queryParam("what", role)
                    .queryParamIfPresent("where", java.util.Optional.ofNullable(location).filter(value -> !value.isBlank()))
                    .queryParam("content-type", "application/json").build().encode().toUri();
            String raw = client.get().uri(uri).retrieve().body(String.class);
            JsonNode results = json.readTree(raw).path("results");
            List<Map<String, Object>> items = new ArrayList<>();
            if (results.isArray()) for (JsonNode item : results) {
                String title = item.path("title").asText("");
                String description = item.path("description").asText("");
                String company = item.path("company").path("display_name").asText("Employer not listed");
                String place = item.path("location").path("display_name").asText("");
                String link = item.path("redirect_url").asText("");
                if (title.isBlank() || !(link.startsWith("https://") || link.startsWith("http://"))) continue;
                String content = (title + " " + description).toLowerCase(Locale.ROOT);
                List<String> matchedSkills = skills.stream().filter(skill -> content.contains(skill.toLowerCase(Locale.ROOT))).distinct().limit(8).toList();
                Map<String, Object> job = new LinkedHashMap<>();
                job.put("id", item.path("id").asText("")); job.put("title", title); job.put("company", company);
                job.put("location", place); job.put("description", description); job.put("url", link);
                job.put("salaryMin", item.path("salary_min").isNumber() ? item.path("salary_min").asDouble() : null);
                job.put("salaryMax", item.path("salary_max").isNumber() ? item.path("salary_max").asDouble() : null);
                job.put("salaryText", ""); job.put("created", item.path("created").asText(""));
                job.put("contractType", item.path("contract_type").asText("")); job.put("matchedSkills", matchedSkills);
                job.put("source", "Adzuna"); job.put("provider", "Adzuna"); items.add(job);
            }
            return Map.of("configured", true, "provider", "Adzuna", "role", role,
                    "location", location == null ? "" : location, "items", items,
                    "total", json.readTree(raw).path("count").asInt(items.size()));
        } catch (RestClientResponseException ex) {
            String message = switch (ex.getStatusCode().value()) {
                case 401, 403 -> "Adzuna rejected the API credentials. Check ADZUNA_APP_ID and ADZUNA_APP_KEY in .env.";
                case 404 -> "Adzuna did not recognize this country endpoint. Check ADZUNA_COUNTRY.";
                case 429 -> "Adzuna search is temporarily rate-limited. Wait a moment, then retry.";
                default -> "Adzuna could not complete the job search (HTTP " + ex.getStatusCode().value() + "). Please retry shortly.";
            };
            throw new ResponseStatusException(HttpStatus.BAD_GATEWAY, message);
        } catch (Exception ex) {
            throw new ResponseStatusException(HttpStatus.BAD_GATEWAY,
                    "The live job provider could not return results right now. Check the country code and try again.");
        }
    }
}
