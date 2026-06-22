# Interview Rubric: DevOps Engineer (JOB-OPS-01)

## 1. Role Specifications
*   **Role Title**: DevOps Engineer
*   **Job ID**: JOB-OPS-01
*   **Department**: Platform Infrastructure
*   **Minimum Experience**: 3 Years
*   **Required Skills**: Terraform, AWS, Docker, CI/CD, Linux, Bash Scripting
*   **Preferred Skills**: Kubernetes, Ansible, Prometheus, IAM Security

---

## 2. Avery's Keyword Listening Guide
Listen for these high-priority infrastructure terms and engineering concepts during the candidate's screening to dynamically adjust scoring:
*   **Technical (Skills)**: `Terraform state`, `infrastructure as code`, `AWS VPC`, `IAM roles`, `Docker multi-stage builds`, `CI/CD pipelines`, `Linux shell scripting`, `Kubernetes pods`, `Ansible playbooks`, `Prometheus metrics`, `blue-green deployments`, `canary releases`.
*   **Experience (Scenarios)**: `zero downtime deployments`, `automated environment spin-up`, `container security scans`, `monitoring dashboards`, `incident response`, `refactoring legacy pipelines`.
*   **Fit & Communication**: `collaboration with developers`, `system reliability ownership`, `blameless post-mortems`, `operational excellence`.

---

## 3. Core Interview Questions & Guidelines
### Question 1: Infrastructure as Code & AWS Cloud
> *"Could you please introduce yourself and outline your experience as a DevOps Engineer? Specifically, how have you utilized Terraform and AWS to automate, scale, and secure enterprise platform deployments?"*
*   **Avery's Guide**: The candidate should showcase Terraform mastery. Listen for modular directory layouts, remote state locking (e.g. S3 with DynamoDB), and IAM security isolation inside VPC architectures.

### Question 2: Containerization & CI/CD Pipelines
> *"Describe a scenario where you migrated or optimized a legacy build/deploy pipeline. How did you structure your Docker configurations and CI/CD parameters to ensure fast, reliable, and secure release gates?"*
*   **Avery's Guide**: Look for concrete optimization efforts. Listen for Docker multi-stage builds to decrease image sizes, container security scanning (e.g. Trivy), automated testing integrations, and safe deployment methodologies like canary or blue-green.

### Question 3: Observability, Security, & Operational Reliability
> *"How do you approach platform monitoring and incident recovery? For example, how do you configure alerts in Prometheus and balance security constraints like IAM policies with developer speed?"*
*   **Avery's Guide**: DevOps is about reliability. Listen for service metrics, automated alarms, log aggregation, and the principle of least privilege in IAM configuration.

---

## 4. 1-5 Scoring Rubric

### Infrastructure Automation (Terraform, Cloud)
*   **Score 1-2 (Developing)**: Manually provisions resources in AWS. Writes flat, unparameterized Terraform scripts without understanding state locking.
*   **Score 3 (Proficient)**: Writes modular Terraform configurations, maintains remote states securely, and understands standard AWS architectures (VPCs, EC2, IAM, S3).
*   **Score 5 (Outstanding)**: Expert-level architect. Implements advanced Terraform workspaces, manages complex multi-account AWS organizations, and automates full environment lifecycles safely.

### Build & Deploy Pipelines (Docker, CI/CD)
*   **Score 1-2 (Developing)**: Basic knowledge of simple GitHub actions or Jenkins, but cannot configure container security, multi-stage builds, or complex deployment techniques.
*   **Score 3 (Proficient)**: Implements automated Docker multi-stage pipelines with static testing gates, and deploys builds to AWS or Kubernetes clusters.
*   **Score 5 (Outstanding)**: Re-architects enterprise-scale pipelines for zero-downtime releases (canary/blue-green). Integrates compliance gates, parallel performance testing, and automated rollbacks.

### Systems Engineering & Observability (Linux, Prometheus)
*   **Score 1-2 (Developing)**: Minimal Linux system administration capacity. Struggles to explain platform metric aggregation or write robust Bash scripts.
*   **Score 3 (Proficient)**: Confident in Linux admin, structures robust Bash automation scripts, and configures standard Prometheus metrics and alerts.
*   **Score 5 (Outstanding)**: Master systems operator. Designs high-performance monitoring/alerting systems, runs distributed Kubernetes clustering, and has deep incident triage experience.
