import json
import os
import re
import sys
import urllib.request


def extract_failure_lines(log_text: str) -> str:
    lines = log_text.splitlines()
    error_lines = [
        line
        for line in lines
        if re.search(
            r"\[ERROR\]|FAILURE|Exception|AssertionFailedError|BUILD FAILURE",
            line,
        )
    ]
    snippet = "\n".join(error_lines[-30:]) if error_lines else "\n".join(lines[-40:])
    return snippet[:3500]


def analyze_with_claude(snippet: str, api_key: str) -> str:
    payload = {
        "model": "claude-3-5-sonnet-latest",
        "max_tokens": 450,
        "messages": [
            {
                "role": "user",
                "content": (
                    "Analyze this failed CI/CD build log. Return concise Markdown with:\n"
                    "1. **Root Cause**\n2. **Affected File/Step**\n3. **Suggested Fix**\n\n"
                    f"```\n{snippet}\n```"
                ),
            }
        ],
    }
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
        return body["content"][0]["text"]


def fallback_analysis(snippet: str) -> str:
    cause = "Maven build or unit test failure detected in CI logs."
    fix = "Inspect the failing test assertion or compiler error above and re-run `mvn -B test` locally."
    if "Java 17 is not supported" in snippet or "Java 21 or newer" in snippet:
        cause = "The SonarScanner runtime requires Java 21, but the CI agent is running Java 17."
        fix = "Use Sonar Maven Scanner 5.9.0.7382 or newer with JRE auto-provisioning enabled, or run the scan with JDK 21."
    elif "No plugin found for prefix 'sonar'" in snippet:
        cause = "Maven could not resolve the SonarQube plugin prefix in the SonarQube Scan stage."
        fix = "Declare `org.sonarsource.scanner.maven:sonar-maven-plugin` in `pom.xml` or invoke it by full coordinates in the Jenkinsfile."
    elif "AssertionFailedError" in snippet or "Tests run:" in snippet:
        cause = "A JUnit test assertion failed during the `mvn test` stage."
        fix = "Check `src/test/java/com/whyshubham/AppTest.java` against expected service output."
    elif "COMPILATION ERROR" in snippet:
        cause = "Java compilation failed due to a syntax or type mismatch."
        fix = "Fix the compiler error reported in `[ERROR]` lines and verify with `mvn compile`."
    elif "QUALITY GATE STATUS: FAILED" in snippet:
        cause = "Maven build and tests completed, but SonarCloud rejected the analysis at its Quality Gate."
        fix = "Open the SonarCloud project Quality Gate details to identify the failed condition; the CI log reports only the gate status."
    return (
        f"### Automated Build-Failure Analysis\n\n"
        f"* **Root Cause:** {cause}\n"
        f"* **Suggested Fix:** {fix}\n\n"
        f"<details><summary>Extracted Log Snippet</summary>\n\n```text\n{snippet}\n```\n</details>"
    )


def post_github_comment(markdown_body: str) -> None:
    token = os.getenv("GITHUB_TOKEN")
    repo = os.getenv("GITHUB_REPOSITORY")
    pr_number = os.getenv("PR_NUMBER", "").strip()

    if not token or not repo or not pr_number:
        print(markdown_body)
        return

    url = f"https://api.github.com/repos/{repo}/issues/{pr_number}/comments"
    req = urllib.request.Request(
        url,
        data=json.dumps({"body": markdown_body}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        print(f"Posted GitHub PR comment: HTTP {resp.status}")


def main() -> None:
    log_path = sys.argv[1] if len(sys.argv) > 1 else "build.log"
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
            log_text = f.read()
    else:
        log_text = "No build.log captured."

    snippet = extract_failure_lines(log_text)
    api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()

    if api_key:
        try:
            report = (
                "### AI-Assisted Build-Failure Analysis (Claude)\n\n"
                + analyze_with_claude(snippet, api_key)
            )
        except Exception as exc:
            report = (
                fallback_analysis(snippet)
                + f"\n\n*(Claude API fallback triggered: {exc})*"
            )
    else:
        report = fallback_analysis(snippet)

    post_github_comment(report)


if __name__ == "__main__":
    main()
