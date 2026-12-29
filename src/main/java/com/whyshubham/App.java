package com.whyshubham;

import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;

public class App {
    private static HttpServer server;

    public static String healthStatus() {
        return "{\"status\":\"UP\",\"service\":\"ai-cicd-failure-analyzer\"}";
    }

    public static HttpServer createServer(int port) throws IOException {
        HttpServer server = HttpServer.create(new InetSocketAddress(port), 0);
        server.createContext("/health", exchange -> {
            byte[] response = healthStatus().getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().add("Content-Type", "application/json");
            exchange.sendResponseHeaders(200, response.length);
            try (OutputStream os = exchange.getResponseBody()) {
                os.write(response);
            }
        });
        return server;
    }

    static HttpServer startServer(int port) throws IOException {
        server = createServer(port);
        server.start();
        return server;
    }

    static HttpServer startApplication(int port) throws IOException {
        HttpServer startedServer = startServer(port);
        System.out.println("Server running on port " + port);
        return startedServer;
    }

    static void stopServer() {
        if (server != null) {
            server.stop(0);
            server = null;
        }
    }

    public static void main(String[] args) throws IOException {
        int port = Integer.parseInt(System.getenv().getOrDefault("PORT", "8080"));
        startApplication(port);
    }
}
