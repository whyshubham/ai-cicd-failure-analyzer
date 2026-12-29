package com.whyshubham;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.sun.net.httpserver.HttpServer;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import org.junit.jupiter.api.Test;

class AppTest {
    @Test
    void healthEndpointReturnsUpStatus() {
        String response = App.healthStatus();
        assertTrue(response.contains("\"status\":\"UP\""));
    }

    @Test
    void healthEndpointReturnsJsonResponse() throws Exception {
        HttpServer server = App.createServer(0);
        server.start();

        try {
            HttpRequest request = HttpRequest.newBuilder(
                    URI.create("http://localhost:" + server.getAddress().getPort() + "/health"))
                    .GET()
                    .build();
            HttpResponse<String> response =
                    HttpClient.newHttpClient().send(request, HttpResponse.BodyHandlers.ofString());

            assertEquals(200, response.statusCode());
            assertEquals("application/json", response.headers().firstValue("Content-Type").orElse(""));
            assertEquals(App.healthStatus(), response.body());
        } finally {
            server.stop(0);
        }
    }

    @Test
    void startAndStopServerLifecycle() throws Exception {
        HttpServer server = App.startApplication(0);
        try {
            HttpRequest request = HttpRequest.newBuilder(
                    URI.create("http://localhost:" + server.getAddress().getPort() + "/health"))
                    .GET()
                    .build();
            HttpResponse<String> response =
                    HttpClient.newHttpClient().send(request, HttpResponse.BodyHandlers.ofString());
            assertEquals(200, response.statusCode());
        } finally {
            App.stopServer();
        }
    }

    @Test
    void stopServerIsSafeWhenServerIsNotRunning() {
        assertDoesNotThrow(App::stopServer);
    }

    @Test
    void geminiFailureAnalysisProof() {
        assertEquals("GEMINI_FAILURE_PROOF_EXPECTED", "GEMINI_FAILURE_PROOF_ACTUAL");
    }
}
