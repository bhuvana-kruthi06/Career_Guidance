package edu.careerguidance.api;

import edu.careerguidance.service.CareerRecommendationService;
import edu.careerguidance.auth.CurrentUser;
import edu.careerguidance.auth.CareerFusionBanditService;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import jakarta.validation.Valid;
import java.util.List;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api/recommendations")
public class RecommendationController {
    private final CareerRecommendationService recommendations;
    private final ObjectProvider<CareerFusionBanditService> fusion;
    public RecommendationController(CareerRecommendationService recommendations, ObjectProvider<CareerFusionBanditService> fusion) { this.recommendations = recommendations; this.fusion = fusion; }

    @PostMapping public List<Map<String, Object>> recommend(@Valid @RequestBody MatchRequest request, @AuthenticationPrincipal CurrentUser user) {
        String strategy = user == null ? "skill_riasec" : fusion.getIfAvailable() == null ? "skill_riasec" : fusion.getIfAvailable().select(user.id());
        try { return recommendations.recommend(request, strategy); }
        catch (IllegalArgumentException error) { throw new ResponseStatusException(HttpStatus.BAD_REQUEST, error.getMessage()); }
    }
}
