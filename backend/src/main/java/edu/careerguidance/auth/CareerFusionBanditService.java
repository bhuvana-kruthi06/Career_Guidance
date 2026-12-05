package edu.careerguidance.auth;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Service;

/** Per-user epsilon-greedy preference tuning; deliberately small and transparent. */
@Service
@ConditionalOnProperty(prefix = "career-guidance.auth", name = "enabled", havingValue = "true")
public class CareerFusionBanditService {
    public static final List<String> STRATEGIES = List.of("skill_riasec", "semantic_hybrid", "interest_weighted");
    private final CareerToolsRepository tools;
    private final boolean semanticEnabled;

    public CareerFusionBanditService(CareerToolsRepository tools,
            @Value("${CAREER_SEMANTIC_ENABLED:false}") boolean semanticEnabled) {
        this.tools = tools; this.semanticEnabled = semanticEnabled;
    }

    public synchronized String select(long userId) {
        Map<String, Object> state = state(userId);
        @SuppressWarnings("unchecked") Map<String, Map<String, Number>> arms = (Map<String, Map<String, Number>>) state.get("arms");
        List<String> available = semanticEnabled ? STRATEGIES : List.of("skill_riasec", "interest_weighted");
        int least = available.stream().mapToInt(name -> arms.get(name).get("trials").intValue()).min().orElse(0);
        List<String> underObserved = available.stream().filter(name -> arms.get(name).get("trials").intValue() == least).toList();
        if (least < 2 || ThreadLocalRandom.current().nextDouble() < 0.15)
            return underObserved.get(ThreadLocalRandom.current().nextInt(underObserved.size()));
        return available.stream().max((left, right) -> Double.compare(value(arms.get(left)), value(arms.get(right)))).orElse("skill_riasec");
    }

    public synchronized Map<String, Object> feedback(long userId, String strategy, boolean helpful, String roleCode) {
        if (!STRATEGIES.contains(strategy)) throw new IllegalArgumentException("Unknown recommendation strategy.");
        Map<String, Object> state = state(userId);
        @SuppressWarnings("unchecked") Map<String, Map<String, Number>> arms = (Map<String, Map<String, Number>>) state.get("arms");
        Map<String, Number> arm = arms.get(strategy);
        arm.put("trials", arm.get("trials").intValue() + 1);
        arm.put(helpful ? "positive" : "negative", arm.get(helpful ? "positive" : "negative").intValue() + 1);
        @SuppressWarnings("unchecked") List<Map<String, Object>> events = (List<Map<String, Object>>) state.get("recentFeedback");
        events.add(Map.of("strategy", strategy, "helpful", helpful, "roleCode", roleCode));
        if (events.size() > 50) events.remove(0);
        tools.saveRecord(userId, "CAREER_FUSION", "state", "Active", state);
        return summary(state);
    }

    private Map<String, Object> state(long userId) {
        Map<String, Object> saved = tools.record(userId, "CAREER_FUSION", "state").map(record -> (Map<String, Object>) record.get("data")).orElse(null);
        if (saved != null && saved.get("arms") instanceof Map<?, ?>) return saved;
        Map<String, Object> arms = new LinkedHashMap<>();
        for (String name : STRATEGIES) arms.put(name, new LinkedHashMap<>(Map.of("trials", 0, "positive", 0, "negative", 0)));
        Map<String, Object> initial = new LinkedHashMap<>(); initial.put("arms", arms); initial.put("recentFeedback", new ArrayList<>());
        return initial;
    }

    private static double value(Map<String, Number> arm) {
        int positive = arm.get("positive").intValue(), negative = arm.get("negative").intValue();
        return (positive + 1.0) / (positive + negative + 2.0);
    }

    @SuppressWarnings("unchecked") private static Map<String, Object> summary(Map<String, Object> state) {
        Map<String, Map<String, Number>> arms = (Map<String, Map<String, Number>>) state.get("arms");
        Map<String, Object> result = new LinkedHashMap<>(); result.put("arms", arms); result.put("policy", "epsilon-greedy user feedback; exploration rate 0.15");
        return result;
    }
}
