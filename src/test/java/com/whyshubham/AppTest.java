package com.whyshubham;

import static org.junit.jupiter.api.Assertions.assertTrue;
import org.junit.jupiter.api.Test;

class AppTest {
    @Test
    void healthEndpointReturnsUpStatus() {
        String response = App.healthStatus();
        assertTrue(response.contains("\"status\":\"UP\""));
    }
}
