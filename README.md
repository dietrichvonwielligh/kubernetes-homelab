# Kubernetes Homelab

GitOps-managed Kubernetes homelab (`staging`) powered by **FluxCD** and **Kustomize**, featuring **SOPS**-encrypted secrets, automated dependency updates via an in-cluster **Renovate** `CronJob`, observability via **kube-prometheus-stack**, and self-hosted **Audiobookshelf** and **Linkding** workloads.

---

## Architecture Overview

```mermaid
flowchart TB
    subgraph External["External Access"]
        Users["Clients / Browsers"]
        Cloudflare["Cloudflare / Ingress"]
    end

    subgraph Git["Git Repository (kubernetes-homelab)"]
        Sops[".sops.yaml\n(Encrypted Secrets)"]
        Clusters["clusters/staging/\n(flux-system, infrastructure.yaml,\nmonitoring.yaml, apps.yaml)"]
        Infra["infrastructure/controllers/\n(Renovate CronJob)"]
        Mon["monitoring/\n(kube-prometheus-stack & Grafana TLS)"]
        Apps["apps/\n(audiobookshelf, linkding)"]
    end

    subgraph Cluster["Kubernetes Cluster (staging)"]
        Flux["FluxCD\n(gotk-components & gotk-sync)"]
        RenovateJob["Renovate CronJob"]
        PromStack["kube-prometheus-stack\n(Prometheus + Grafana)"]
        Audiobookshelf["Audiobookshelf\n(Deployment, Service, PVC)"]
        Linkding["Linkding\n(Deployment, Service, PVC)"]
    end

    Users --> Cloudflare
    Cloudflare --> Audiobookshelf
    Cloudflare --> Linkding

    Clusters --> Flux
    Flux -->|1. Infrastructure| Infra
    Flux -->|2. Monitoring| Mon
    Flux -->|3. Applications| Apps

    Sops -.->|SOPS Decryption| Mon
    Sops -.->|SOPS Decryption| Apps

    Infra --> RenovateJob
    RenovateJob -.->|Opens Update PRs| Git
    Mon --> PromStack
    Apps --> Audiobookshelf
    Apps --> Linkding
