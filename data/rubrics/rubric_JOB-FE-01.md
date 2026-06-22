# Interview Rubric: Senior Frontend Engineer (JOB-FE-01)

## 1. Role Specifications
*   **Role Title**: Senior Frontend Engineer
*   **Job ID**: JOB-FE-01
*   **Department**: Frontend Engineering
*   **Minimum Experience**: 5 Years
*   **Required Skills**: JavaScript, React, TypeScript, Redux, HTML5, CSS3
*   **Preferred Skills**: Next.js, GraphQL, Webpack, TailwindCSS

---

## 2. Avery's Keyword Listening Guide
Listen for these high-priority technical terms and architectural concepts during the candidate's screening to dynamically adjust scoring:
*   **Technical (Skills)**: `TypeScript types`, `Generics`, `React hooks`, `Redux Toolkit`, `RTK Query`, `GraphQL mutations`, `Webpack bundling`, `CSS custom properties`, `Tailwind container queries`, `LCP (Largest Contentful Paint)`, `INP (Interaction to Next Paint)`, `WCAG 2.1 accessibility`.
*   **Experience (Scenarios)**: `component library design`, `design system migration`, `code splitting`, `lazy loading`, `performance auditing`, `CI/CD linting gates`, `unit testing with Jest/RTL`.
*   **Fit & Communication**: `cross-functional collaboration`, `design handoff with Figma`, `mentoring junior devs`, `agile refinement`.

---

## 3. Core Interview Questions & Guidelines
### Question 1: Experience & Technical Breadth
> *"Could you please introduce yourself and walk me through your technical skills and work experience relevant to this Senior Frontend role? Specifically, how have you utilized React and TypeScript to build reusable component architectures?"*
*   **Avery's Guide**: The candidate should outline their background and discuss modular architecture. Listen for a clear separation between business logic and presentational components, proper use of TypeScript generics, and state management strategies (Redux Toolkit vs. React Context).

### Question 2: Complex Problem Solving
> *"Tell me about a particularly challenging frontend performance or responsive design problem you solved in a production app. What was your approach, and how did you measure success?"*
*   **Avery's Guide**: Look for concrete optimization scenarios. The candidate should mention Web Vitals (LCP, INP, CLS), diagnostic tools (Lighthouse, Chrome DevTools), and resolutions like lazy loading, virtualization, or asset compression.

### Question 3: Accessibility, Quality, & Workflows
> *"How do you approach ensuring quality, accessibility, and high performance in your deliverables? For example, how do you verify compliance with WCAG standards and manage smooth handoffs from UI design teams?"*
*   **Avery's Guide**: Senior engineers must advocate for accessibility. Listen for semantic HTML, ARIA attributes, keyboard navigation audits, and testing tools (Axe, screen readers). For handoffs, listen for Figma token synchronization and design system compliance.

---

## 4. 1-5 Scoring Rubric

### Technical Competency (React, TypeScript, State)
*   **Score 1-2 (Developing)**: Basic React knowledge only. Overuses `any` in TypeScript. Struggles to explain Redux flow or component lifecycle.
*   **Score 3 (Proficient)**: Confident in TypeScript typings, React functional components, custom hooks, and Redux Toolkit. Understands modular design.
*   **Score 5 (Outstanding)**: Expert-level. Discusses TypeScript advanced features (generics, mapped types), complex caching policies (RTK Query), and performance-focused component lifecycle optimizations.

### Performance & Web Vitals
*   **Score 1-2 (Developing)**: Vaguely knows Lighthouse but cannot name Core Web Vitals or explain how to optimize them.
*   **Score 3 (Proficient)**: Explains code splitting, image compression, lazy loading, and measures success using standard metrics like LCP.
*   **Score 5 (Outstanding)**: Deep understanding of browser rendering pipelines, INP optimization, cumulative layout shift resolutions, and complex build-time Webpack optimizations.

### Accessibility (A11y) & Standards
*   **Score 1-2 (Developing)**: Minimal focus on accessibility, relies purely on standard div tags.
*   **Score 3 (Proficient)**: Practices semantic HTML, applies key ARIA states, and runs routine Axe or Lighthouse accessibility scans.
*   **Score 5 (Outstanding)**: Expert champion. Integrates automated a11y testing in CI pipelines, conducts screen reader manual evaluations, and ensures full WCAG 2.1 AA keyboard/screen reader compliance.
