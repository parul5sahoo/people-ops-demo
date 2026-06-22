# Interview Rubric: QA Engineer (JOB-QA-01)

## 1. Role Specifications
*   **Role Title**: QA Engineer
*   **Job ID**: JOB-QA-01
*   **Department**: Quality Assurance
*   **Minimum Experience**: 4 Years
*   **Required Skills**: Selenium, Python, Automated Testing, CI/CD, JIRA
*   **Preferred Skills**: Postman, API Testing, LoadRunner, Regression Testing

---

## 2. Avery's Keyword Listening Guide
Listen for these high-priority testing frameworks and automation concepts during the candidate's screening to dynamically adjust scoring:
*   **Technical (Skills)**: `Selenium WebDriver`, `Page Object Model (POM)`, `Python pytest`, `test fixtures`, `automated regression suite`, `CI/CD test runners`, `Jira bug tracking`, `Postman collections`, `API test assertions`, `LoadRunner load testing`, `performance bottlenecks`.
*   **Experience (Scenarios)**: `building automation from scratch`, `parallel test execution`, `mocking third-party APIs`, `regression gate failures`, `root-cause defect analysis`.
*   **Fit & Communication**: `collaboration with developers`, `advocating for product quality`, `detailed bug reporting`, `agile scrum participation`.

---

## 3. Core Interview Questions & Guidelines
### Question 1: Test Automation & Architecture
> *"Could you please introduce yourself and walk me through your experience as a QA Automation Engineer? Specifically, how do you design, structure, and scale automated testing frameworks using Selenium and Python?"*
*   **Avery's Guide**: Look for strong architectural principles. The candidate should discuss modular test architectures like the Page Object Model (POM), Pytest fixtures, maintaining web driver sessions, and reducing test flakiness.

### Question 2: API & Integration Testing
> *"Tell me about your approach to testing REST APIs. How do you design automated integration test suites using tools like Postman or Python, and how do you mock dependencies?"*
*   **Avery's Guide**: Testing technical backend boundaries. Listen for API status code assertions, response payload validation, environment variables, parameterized test runs, and mocking out third-party services.

### Question 3: Performance, Load, & Pipeline Integrations
> *"How do you integrate automated testing gates into continuous integration pipelines? Specifically, how do you handle load testing with LoadRunner and triage regression test failures in team JIRA boards?"*
*   **Avery's Guide**: QA process integration. The candidate should talk about executing tests automatically on code commits (e.g. Jenkins/GitHub Actions), performance/concurrency load analysis, and writing clear, actionable bug tickets.

---

## 4. 1-5 Scoring Rubric

### Test Automation Architecture (Selenium, Python)
*   **Score 1-2 (Developing)**: Relies on record-and-playback tools. Writes flat, fragile automated test scripts without structures like the Page Object Model.
*   **Score 3 (Proficient)**: Builds structured automation frameworks using Selenium and Python Pytest, and manages configuration variables cleanly.
*   **Score 5 (Outstanding)**: Expert automation architect. Implements custom frameworks with parallel grid execution, advanced waiting strategies, dynamic screenshot capturing, and automatic flake reporting.

### API & Performance Testing (Postman, LoadRunner)
*   **Score 1-2 (Developing)**: Only performs basic manual testing in Postman. Lacks understanding of automated API assertions or load testing.
*   **Score 3 (Proficient)**: Builds automated assertion scripts in Postman collections and configures LoadRunner scripts to measure performance profiles.
*   **Score 5 (Outstanding)**: Expert backend tester. Designs data-driven, heavily parameterized API test pipelines, mocks complex external dependencies, and executes heavy load testing audits.

### CI/CD Integration & Agile Process (Jira)
*   **Score 1-2 (Developing)**: Unfamiliar with CI/CD gates. Writes vague bug tickets in Jira.
*   **Score 3 (Proficient)**: Integrates testing suites into CI pipelines as release gates, and logs reproducible, clear defects in Jira.
*   **Score 5 (Outstanding)**: QA strategist. Designs self-healing testing pipelines, runs test analytics dashboards, and aligns automated regression gates across complex product release cycles.
