# AGENTS.md

## Purpose
This is the default local rule file for Java subtrees.
Use it when the task is mostly Java or the current directory contains Java markers.

## Inspect First
- `pom.xml`, `build.gradle*`, and wrapper files
- controllers or handlers near the touched path
- services, repositories, DTOs, and config classes
- tests near the touched code

## Detect The Java Domain
- Spring markers:
  `spring-boot`, `@RestController`, `application.yml`, `src/main/java`
  - also load `.agents/prompts/domains/java-spring.md`

## Keep Stable
- controller, service, repository, and config boundaries
- request and response contracts
- transaction boundaries
- dependency injection and build-tool conventions

## High-Risk Java Areas
- dependency upgrades
- auth, schema, or migration changes
- transaction changes
- public API or event contract changes

## Validation Options
Review the diff and run relevant local tests. After implementation, check compilation as follows:
prefer `scripts/compile*` or root `compile*`, otherwise use the narrowest
Maven or Gradle compile goal without retaining a final distributable artifact.
Do not run `scripts/verify.sh`, `build*` scripts, or final-artifact
builds.

Example local test commands:
- `mvn -pl module -am test`
- `./gradlew :module:test`

Expand local test coverage as needed. Ask before other repository-wide commands.

## Escalation
If a deeper subtree has its own `AGENTS.md`, prefer that local file.
