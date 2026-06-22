# Interview Rubric: Backend Engineer (JOB-ENG-02)

## 1. Role Specifications
*   **Role Title**: Backend Engineer
*   **Job ID**: JOB-ENG-02
*   **Department**: Core Platform
*   **Minimum Experience**: 3 Years
*   **Required Skills**: Go, gRPC, PostgreSQL, Distributed Systems, Redis
*   **Preferred Skills**: Kubernetes, Kafka, Cloud-native architecture

---

## 2. Avery's Keyword Listening Guide
Listen for these high-priority backend architecture terms and concurrency concepts during the candidate's screening to dynamically adjust scoring:
*   **Technical (Skills)**: `Go goroutines`, `channels`, `gRPC services`, `protocol buffers`, `PostgreSQL index types`, `connection pooling`, `distributed tracing`, `Redis caching strategies`, `Kafka message brokers`, `idempotency`, `microservices architecture`.
*   **Experience (Scenarios)**: `API optimization`, `query profiling`, `concurrency bug resolution`, `message-driven messaging`, `database schema migration`, `scaling distributed storage`.
*   **Fit & Communication**: `collaborating with frontend developers`, `technical tradeoffs explanation`, `system diagramming`, `robust API design practices`.

---

## 3. Core Interview Questions & Guidelines
### Question 1: Distributed Architecture & APIs
> *"Could you please introduce yourself and walk me through your backend engineering experience? Specifically, how have you utilized Go and gRPC to build scalable distributed microservices?"*
*   **Avery's Guide**: Listen for deep technical capability in Go and service communication. The candidate should talk about gRPC vs HTTP/JSON, write high-performance RPC boundaries, utilize Protocol Buffers, and coordinate concurrent tasks safely in Go (e.g., context propagation, goroutine throttling).

### Question 2: High Performance Databases & Caching
> *"Tell me about a time you had to profile and optimize a slow database query or implement a distributed caching strategy under high load. What tools did you use, and what was the outcome?"*
*   **Avery's Guide**: Look for database engineering details. Listen for query execution plans (`EXPLAIN ANALYZE`), index optimizations (B-Tree, GIN, Partial Indexes), PostgreSQL connection tuning, and Redis caching patterns (e.g. Cache-Aside, Write-Through, cache invalidation policies).

### Question 3: Message-Driven Systems & Cloud-Native Scaling
> *"How do you approach designing distributed systems for high reliability? For example, how do you integrate message brokers like Kafka and ensure idempotency across asynchronous microservices?"*
*   **Avery's Guide**: Listen for enterprise architectural patterns. The candidate should discuss handling consumer failures, offset management, retry queues, and technical trade-offs of using message queues vs synchronous APIs.

---

## 4. 1-5 Scoring Rubric

### Go Programming & Concurrency
*   **Score 1-2 (Developing)**: Basic Go syntax only. Does not understand goroutines or maps concurrent memory unsafely (e.g., data races).
*   **Score 3 (Proficient)**: Confident in Go. Safely structures concurrency using channels, waitgroups, mutexes, and follows solid REST or gRPC API patterns.
*   **Score 5 (Outstanding)**: Advanced backend wizard. Writes complex concurrent workflows with context cancellation, profiling memory using pprof, and implementing low-latency custom IPC interfaces.

### Database Design & Optimization (PostgreSQL, Redis)
*   **Score 1-2 (Developing)**: Lacks database indexing knowledge. Writes highly inefficient N+1 queries. No experience with Redis or caching structures.
*   **Score 3 (Proficient)**: Analyzes queries using `EXPLAIN`, adds database indices, manages schemas cleanly, and designs robust Redis Cache-Aside loops.
*   **Score 5 (Outstanding)**: Expert DBA-level engineer. Solves distributed race conditions, manages database partitioning, custom optimizes slow transactions, and handles cache stampedes elegantly.

### Distributed Systems Architecture (gRPC, Kafka)
*   **Score 1-2 (Developing)**: Minimal distributed systems experience. Basic monolithic focus. Unfamiliar with event brokers or message retry systems.
*   **Score 3 (Proficient)**: Defines microservices using gRPC/Protobuf, implements synchronous RPC patterns, and integrates simple message producers/consumers with Kafka.
*   **Score 5 (Outstanding)**: Master systems architect. Designs transactional outbox patterns, enforces exact-once message delivery, maps distributed tracing systems, and leads decoupled cloud-native systems.
