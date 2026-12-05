package edu.careerguidance.service;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.nio.file.Path;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

/** English text-tone signal via VADER; it never contributes to a candidate skill/readiness score. */
@Service
public class VaderSentimentService {
    private final ObjectMapper mapper;
    private final Path projectRoot;
    private final String python;

    public VaderSentimentService(ObjectMapper mapper,
            @Value("${career-guidance.project-root:.}") String root,
            @Value("${career-guidance.python-executable:python}") String python) {
        this.mapper = mapper; this.projectRoot = Path.of(root).toAbsolutePath().normalize(); this.python = python;
    }

    public Map<String, Object> analyze(String text) {
        if (text == null || text.isBlank() || text.length() > 3000) return unavailable();
        try {
            Path executable = Path.of(python);
            if (!executable.isAbsolute()) executable = projectRoot.resolve(executable).normalize();
            Process process = new ProcessBuilder(executable.toString(), projectRoot.resolve("backend/vader_cli.py").toString())
                    .directory(projectRoot.toFile()).start();
            CompletableFuture<String> stdout = CompletableFuture.supplyAsync(() -> read(process.getInputStream()));
            CompletableFuture<String> stderr = CompletableFuture.supplyAsync(() -> read(process.getErrorStream()));
            try (var input = process.getOutputStream()) { mapper.writeValue(input, Map.of("text", text)); }
            if (!process.waitFor(5, TimeUnit.SECONDS)) { process.destroyForcibly(); return unavailable(); }
            String output = stdout.get(1, TimeUnit.SECONDS); stderr.get(1, TimeUnit.SECONDS);
            if (process.exitValue() != 0) return unavailable();
            return mapper.readValue(output, new TypeReference<>() {});
        } catch (Exception ex) { return unavailable(); }
    }

    private static String read(java.io.InputStream stream) {
        try { return new String(stream.readAllBytes(), java.nio.charset.StandardCharsets.UTF_8); }
        catch (IOException ex) { return ""; }
    }

    private static Map<String, Object> unavailable() {
        return Map.of("available", false, "languageSupported", false, "label", "not_analyzed");
    }
}
