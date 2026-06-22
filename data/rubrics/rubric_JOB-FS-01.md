# Interview Rubric: Full Stack Developer (JOB-FS-01)

## 1. Role Specifications
*   **Role Title**: Full Stack Developer
*   **Job ID**: JOB-FS-01
*   **Department**: Engineering
*   **Minimum Experience**: 3 Years
*   **Required Skills**: React, Node.js, Express, MongoDB, JavaScript
*   **Preferred Skills**: AWS, Docker, REST APIs, TypeScript

---

## 2. Avery's Keyword Listening Guide
Listen for these high-priority full-stack engineering terms and web development concepts during the candidate's screening to dynamically adjust scoring:
*   **Technical (Skills)**: `React state management`, `Express routing`, `Node.js middleware`, `MongoDB schema design`, `Mongoose models`, `JWT authentication`, `TypeScript interfaces`, `RESTful endpoints`, `Docker containerization`, `AWS deployment`, `CORS configuration`, `async/await patterns`.
*   **Experience (Scenarios)**: `end-to-end feature delivery`, `optimizing database queries`, `resolving CORS issues`, `building secure login logic`, `deploying multi-container apps`.
*   **Fit & Communication**: `cross-stack versatility`, `product empathy`, `tradeoffs of SQL vs NoSQL`, `clear technical explanation`.

---

## 3. Core Interview Questions & Guidelines
### Question 1: Frontend & Backend Synergy
> *"Could you please introduce yourself and walk me through your full stack development experience? Specifically, how do you manage seamless data flow between a React frontend and a Node.js/Express backend?"*
*   **Avery's Guide**: The candidate should outline clean stack boundaries. Listen for designing consistent RESTful APIs, securing endpoints (e.g. JWT tokens, session management), CORS error resolution, and structuring state on both sides of the network.

### Question 2: NoSQL Database Modeling & Queries
> *"Describe how you model data and optimize queries in MongoDB for performance. How do you design schemas and handle database relationships in a non-relational environment?"*
*   **Avery's Guide**: Look for database design principles. Listen for using Mongoose ODM, embedding vs referencing data models, setting database indexes, and running performance profiles on slow aggregation queries.

### Question 3: DevOps & Containerized Deployments
> *"How do you approach deploying and containerizing a full stack application? For example, how do you utilize Docker and host your services on cloud providers like AWS?"*
*   **Avery's Guide**: Looking for practical operational capabilities. Listen for Dockerfiles for React/Node, configuring multi-container services with docker-compose, and hosting on cloud platforms (e.g., AWS EC2, Elastic Beanstalk, ECS).

---

## 4. 1-5 Scoring Rubric

### Full Stack Architecture (React, Node, Express)
*   **Score 1-2 (Developing)**: Only comfortable on one side of the stack. Struggles with basic Express routing or React component state. Does not implement proper security checks.
*   **Score 3 (Proficient)**: Builds cohesive full-stack features, writes structured Express APIs, implements JWT-based login, and connects standard React clients.
*   **Score 5 (Outstanding)**: Elite architect. Implements high-end security practices, designs real-time full-stack sync architectures, and writes strongly-typed TypeScript applications.

### Database Engineering (MongoDB)
*   **Score 1-2 (Developing)**: Poor schema design. Relies on highly inefficient full collection scans. Does not understand NoSQL modeling tradeoffs.
*   **Score 3 (Proficient)**: Designs standard schemas using Mongoose ODM, sets appropriate field indexes, and creates nested database structures.
*   **Score 5 (Outstanding)**: Database specialist. Optimizes complex database aggregation pipelines, manages replica sets, and handles heavy database writes.

### Deployment & DevOps (Docker, AWS)
*   **Score 1-2 (Developing)**: Manual local-only developer. Cannot configure Docker files or explain how cloud hosting works.
*   **Score 3 (Proficient)**: Writes Dockerfiles, runs containers locally, and deploys full stack applications to AWS environments.
*   **Score 5 (Outstanding)**: Operations leader. Designs production-grade multi-container setups, implements CI/CD release pipelines, and orchestrates high-availability cloud platforms.
