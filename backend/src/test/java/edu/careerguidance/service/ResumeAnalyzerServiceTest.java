package edu.careerguidance.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.Mockito.mock;
import static org.springframework.test.util.AssertionErrors.fail;

import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.pdmodel.PDPage;
import org.apache.pdfbox.pdmodel.PDPageContentStream;
import org.apache.pdfbox.pdmodel.encryption.AccessPermission;
import org.apache.pdfbox.pdmodel.encryption.StandardProtectionPolicy;
import org.apache.pdfbox.pdmodel.font.Standard14Fonts;
import org.apache.pdfbox.pdmodel.font.PDType1Font;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;

class ResumeAnalyzerServiceTest {
    private ResumeAnalyzerService analyzer;

    @BeforeEach
    void setUp() {
        analyzer = new ResumeAnalyzerService(mock(CareerCatalogService.class));
    }

    @Test
    void extractsSyntheticTextResumeAndReturnsBoundedHeuristicScore() throws Exception {
        byte[] pdf = pdfWithText(List.of(
                "Jordan Taylor", "jordan@example.test", "+1 555-013-2200", "linkedin.com/in/jordantaylor",
                "Skills", "Java, Python, SQL, React", "Education", "Bachelor of Science in Computer Science",
                "Projects", "Built a dashboard using SQL and React.", "Experience", "Responsible for updating analytics reports.",
                "Certifications", "AWS Cloud Practitioner"));

        Map<String, Object> result = analyzer.analyze(pdf, null);
        @SuppressWarnings("unchecked") Map<String, Object> extracted = (Map<String, Object>) result.get("extracted");
        @SuppressWarnings("unchecked") Map<String, Object> report = (Map<String, Object>) result.get("report");

        assertEquals("Jordan Taylor", extracted.get("name"));
        assertEquals("jordan@example.test", extracted.get("email"));
        assertTrue(((List<?>) extracted.get("skills")).containsAll(List.of("Java", "Python", "SQL", "React")));
        assertFalse(((List<?>) extracted.get("projects")).isEmpty());
        assertTrue(((Number) report.get("atsScore")).intValue() >= 0);
        assertTrue(((Number) report.get("atsScore")).intValue() <= 100);
        assertEquals("General resume review", report.get("targetRoleTitle"));
    }

    @Test
    void rejectsPdfWithoutSelectableText() throws Exception {
        byte[] pdf = pdfWithText(List.of());
        ResponseStatusException error = expectUnprocessable(() -> analyzer.analyze(pdf, null));
        assertTrue(error.getReason().contains("No selectable text"));
    }

    @Test
    void rejectsMalformedPdfWithoutLeakingParserDetails() {
        ResponseStatusException error = expectUnprocessable(() -> analyzer.analyze("not a pdf".getBytes(StandardCharsets.UTF_8), null));
        assertTrue(error.getReason().contains("PDF could not be read"));
    }

    @Test
    void rejectsEncryptedPdf() throws Exception {
        byte[] pdf;
        try (PDDocument document = new PDDocument(); ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            document.addPage(new PDPage());
            StandardProtectionPolicy policy = new StandardProtectionPolicy("synthetic-owner", "synthetic-user", new AccessPermission());
            policy.setEncryptionKeyLength(128);
            document.protect(policy);
            document.save(output);
            pdf = output.toByteArray();
        }
        ResponseStatusException error = expectUnprocessable(() -> analyzer.analyze(pdf, null));
        assertTrue(error.getReason().contains("encrypted") || error.getReason().contains("could not be read"));
    }

    @Test
    void rejectsPdfOverPageLimit() throws Exception {
        byte[] pdf;
        try (PDDocument document = new PDDocument(); ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            for (int page = 0; page < 16; page++) document.addPage(new PDPage());
            document.save(output);
            pdf = output.toByteArray();
        }
        ResponseStatusException error = expectUnprocessable(() -> analyzer.analyze(pdf, null));
        assertTrue(error.getReason().contains("1 to 15 pages"));
    }

    private static byte[] pdfWithText(List<String> lines) throws Exception {
        try (PDDocument document = new PDDocument(); ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            PDPage page = new PDPage();
            document.addPage(page);
            if (!lines.isEmpty()) {
                try (PDPageContentStream content = new PDPageContentStream(document, page)) {
                    content.beginText();
                    content.setFont(new PDType1Font(Standard14Fonts.FontName.HELVETICA), 11);
                    content.newLineAtOffset(48, 740);
                    for (String line : lines) {
                        content.showText(line);
                        content.newLineAtOffset(0, -16);
                    }
                    content.endText();
                }
            }
            document.save(output);
            return output.toByteArray();
        }
    }

    private static ResponseStatusException expectUnprocessable(Runnable operation) {
        try {
            operation.run();
            fail("Expected PDF parsing to reject the input.");
        } catch (ResponseStatusException error) {
            assertEquals(HttpStatus.UNPROCESSABLE_ENTITY, error.getStatusCode());
            return error;
        }
        throw new AssertionError("Expected PDF parsing to reject the input.");
    }
}
