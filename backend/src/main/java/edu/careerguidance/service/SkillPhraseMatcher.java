package edu.careerguidance.service;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.Arrays;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

/** Curated, explainable skill phrase normalization used for resume evidence and resource lookup. */
public final class SkillPhraseMatcher {
    private static final Map<String, List<String>> ALIASES = aliases();

    private SkillPhraseMatcher() { }

    public static Optional<Match> find(String text, String canonicalSkill) {
        if (text == null || text.isBlank() || canonicalSkill == null || canonicalSkill.isBlank()) return Optional.empty();
        Matcher exact = pattern(canonicalSkill).matcher(text);
        if (exact.find()) return Optional.of(new Match(exact.group(), exact.start(), true));
        for (String alias : ALIASES.getOrDefault(key(canonicalSkill), List.of())) {
            Matcher matcher = pattern(alias).matcher(text);
            if (matcher.find()) return Optional.of(new Match(matcher.group(), matcher.start(), false));
        }
        return Optional.empty();
    }

    public static boolean equivalent(String first, String second) {
        return find(first, second).isPresent() || find(second, first).isPresent();
    }

    public static String evidenceLine(String text, Match match, int maxChars) {
        if (text == null || match == null) return "";
        int start = text.lastIndexOf('\n', Math.max(0, match.start() - 1)) + 1;
        int end = text.indexOf('\n', match.start());
        if (end < 0) end = text.length();
        String line = text.substring(start, end).trim();
        if (line.length() <= maxChars) return line;
        int phraseOffset = Math.max(0, match.start() - start);
        int left = Math.max(0, phraseOffset - maxChars / 3);
        int right = Math.min(line.length(), left + maxChars);
        if (right - left < maxChars) left = Math.max(0, right - maxChars);
        return (left > 0 ? "…" : "") + line.substring(left, right).trim() + (right < line.length() ? "…" : "");
    }

    private static Pattern pattern(String phrase) {
        String flexible = Arrays.stream(phrase.trim().split("\\s+"))
                .map(Pattern::quote).collect(Collectors.joining("\\s+"));
        return Pattern.compile("(?i)(?<![\\p{Alnum}])" + flexible + "(?![\\p{Alnum}])");
    }

    private static String key(String phrase) { return phrase.toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9]", ""); }

    private static Map<String, List<String>> aliases() {
        Map<String, List<String>> values = new LinkedHashMap<>();
        add(values, "JavaScript", "Java Script", "ECMAScript", "JS");
        add(values, "TypeScript", "Type Script", "TS");
        add(values, "React", "React.js", "ReactJS");
        add(values, "Node.js", "NodeJS", "Node JS");
        add(values, "SQL", "Structured Query Language");
        add(values, "PostgreSQL", "Postgres");
        add(values, "MySQL", "My SQL");
        add(values, "AWS", "Amazon Web Services");
        add(values, "Google Cloud", "Google Cloud Platform", "GCP");
        add(values, "Azure", "Microsoft Azure");
        add(values, "Machine Learning", "ML");
        add(values, "Data Visualization", "Data Visualisation", "Data Viz");
        add(values, "Power BI", "PowerBI");
        add(values, "Kubernetes", "K8s");
        add(values, "REST APIs", "REST API", "RESTful APIs", "RESTful API");
        add(values, "CI/CD", "Continuous Integration/Continuous Deployment", "Continuous Integration and Continuous Deployment");
        add(values, "C++", "C plus plus");
        add(values, "Problem Solving", "Problem-Solving");
        return Map.copyOf(values);
    }

    private static void add(Map<String, List<String>> values, String canonical, String... aliases) {
        List<String> entries = new ArrayList<>(List.of(aliases));
        entries.sort((a, b) -> Integer.compare(b.length(), a.length()));
        values.put(key(canonical), List.copyOf(entries));
    }

    public record Match(String phrase, int start, boolean exact) { }
}
