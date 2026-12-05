package edu.careerguidance.service;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import org.springframework.stereotype.Service;

/** In-memory O*NET occupation-skill-interest graph used for transparent role-to-role links. */
@Service
public class CareerKnowledgeGraphService {
    private final CareerCatalogService careers;
    private volatile Map<String, RoleNode> graph;

    public CareerKnowledgeGraphService(CareerCatalogService careers) { this.careers = careers; }

    public Map<String, Object> neighborhood(String roleCode, int limit) {
        RoleNode source = nodes().get(roleCode);
        if (source == null) return Map.of("basis", "O*NET occupation, skill, and RIASEC graph", "relatedRoles", List.of(), "edges", List.of());
        List<Related> related = new ArrayList<>();
        for (RoleNode candidate : nodes().values()) {
            if (candidate.code().equals(roleCode)) continue;
            Set<String> shared = new HashSet<>(source.skills().keySet()); shared.retainAll(candidate.skills().keySet());
            Set<String> union = new HashSet<>(source.skills().keySet()); union.addAll(candidate.skills().keySet());
            boolean interestOverlap = source.interests().stream().anyMatch(candidate.interests()::contains);
            if (shared.isEmpty() && !interestOverlap) continue;
            double skillSimilarity = union.isEmpty() ? 0 : shared.size() * 100.0 / union.size();
            double affinity = skillSimilarity * 0.85 + (interestOverlap ? 15 : 0);
            List<String> names = shared.stream().map(id -> source.skills().getOrDefault(id, candidate.skills().get(id)))
                    .sorted(String.CASE_INSENSITIVE_ORDER).limit(5).toList();
            related.add(new Related(candidate, affinity, names, interestOverlap));
        }
        List<Related> top = related.stream().sorted(Comparator.comparingDouble(Related::affinity).reversed()
                .thenComparing(item -> item.node().title(), String.CASE_INSENSITIVE_ORDER)).limit(Math.max(1, Math.min(limit, 5))).toList();
        List<Map<String, Object>> roles = top.stream().map(item -> {
            Map<String, Object> value = new LinkedHashMap<>(); value.put("onetSocCode", item.node().code());
            value.put("title", item.node().title()); value.put("similarityPercent", Math.round(item.affinity()));
            value.put("sharedSkills", item.sharedSkills()); value.put("sharedInterest", item.interestOverlap());
            value.put("relationship", item.sharedSkills().isEmpty() ? "Shared RIASEC interest family" : "Shared O*NET skills" );
            return value;
        }).toList();
        List<Map<String, Object>> edges = top.stream().map(item -> Map.<String, Object>of(
                "from", source.code(), "to", item.node().code(), "type", item.sharedSkills().isEmpty() ? "RIASEC_INTEREST_OVERLAP" : "SHARED_ONET_SKILLS",
                "sharedSkills", item.sharedSkills(), "weight", Math.round(item.affinity()))).toList();
        return Map.of("basis", "O*NET occupation-skill and RIASEC associations; links are inferred from shared attributes",
                "sourceRole", Map.of("onetSocCode", source.code(), "title", source.title()), "relatedRoles", roles, "edges", edges);
    }

    private Map<String, RoleNode> nodes() {
        Map<String, RoleNode> current = graph;
        if (current != null) return current;
        synchronized (this) {
            if (graph != null) return graph;
            Map<String, RoleNode> built = new HashMap<>();
            for (Map<String, Object> career : careers.allDetails()) {
                String code = String.valueOf(career.getOrDefault("onet_soc_code", ""));
                if (code.isBlank()) continue;
                Map<String, String> skills = new HashMap<>();
                Object raw = career.get("requirements");
                if (raw instanceof List<?> list) for (Object row : list) if (row instanceof Map<?, ?> requirement) {
                    Object idValue = requirement.containsKey("element_id") ? requirement.get("element_id") : requirement.get("element_name");
                    Object nameValue = requirement.get("element_name");
                    String id = String.valueOf(idValue == null ? "" : idValue);
                    String name = String.valueOf(nameValue == null ? "" : nameValue);
                    if (!id.isBlank() && !name.isBlank()) skills.put(id, name);
                }
                Set<String> interests = new HashSet<>();
                for (String key : List.of("riasec_top1", "riasec_top2", "riasec_top3")) {
                    Object value = career.get(key); if (value != null && !String.valueOf(value).isBlank() && !"?".equals(value))
                        interests.add(String.valueOf(value).toUpperCase(Locale.ROOT));
                }
                built.put(code, new RoleNode(code, String.valueOf(career.getOrDefault("occupation_title", code)), Map.copyOf(skills), Set.copyOf(interests)));
            }
            graph = Map.copyOf(built); return graph;
        }
    }

    private record RoleNode(String code, String title, Map<String, String> skills, Set<String> interests) {}
    private record Related(RoleNode node, double affinity, List<String> sharedSkills, boolean interestOverlap) {}
}
