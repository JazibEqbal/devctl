# Prometheus

## 1. What is Prometheus?

-   Open-source monitoring and alerting toolkit.
-   Primarily **pull-based**: Prometheus periodically scrapes metrics
    from HTTP endpoints.
-   Stores metrics as time series and provides **PromQL** for querying.
-   Commonly used for application, infrastructure and Kubernetes
    monitoring.

## 2. Core architecture and components

  -----------------------------------------------------------------------
  Component                           Purpose
  ----------------------------------- -----------------------------------
  Prometheus server                   Scrapes targets, stores metrics and
                                      evaluates queries/rules

  TSDB                                Stores time-series data locally

  Exporter                            Exposes metrics for systems that do
                                      not expose Prometheus metrics
                                      natively

  Service discovery                   Finds scrape targets dynamically
                                      (e.g. Kubernetes Pods/Services)

  PromQL                              Query language for filtering,
                                      aggregating and calculating metrics

  Alertmanager                        Groups, routes, silences and
                                      inhibits alerts; sends
                                      notifications

  Pushgateway                         Accepts metrics from short-lived
                                      batch jobs; not a replacement for
                                      scraping long-running services
  -----------------------------------------------------------------------

**Typical flow:** Application/exporter exposes `/metrics` → Prometheus
scrapes it → TSDB stores samples → PromQL/Grafana queries the data →
alerting rules may send alerts to Alertmanager.

## 3. Metrics and labels

A time series is identified by its metric name and complete set of
labels.

Example:

``` promql
http_requests_total{method="GET", status="200"}
```

-   **Counter:** Monotonically increases, except when reset (e.g. total
    requests).
-   **Gauge:** Can increase or decrease (e.g. current memory usage).
-   **Histogram:** Records observations in buckets and exposes
    `_bucket`, `_sum`, `_count` series (e.g. request latency).
-   **Summary:** Calculates streaming quantiles and exposes `_sum` and
    `_count`; quantiles are generally not aggregatable across instances.

Avoid high-cardinality labels such as user IDs, request IDs or raw URLs.
Each unique label combination creates another time series.

## 4. Scraping and configuration

A scrape job defines how Prometheus collects metrics.

``` yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: product-api
    metrics_path: /metrics
    static_configs:
      - targets: ["product-api-service:80"]
```

-   `scrape_interval`: How often targets are scraped.
-   `job_name`: Identifies a group of targets.
-   `metrics_path`: Metrics endpoint path; defaults to `/metrics`.
-   `targets`: Hostnames/IPs and ports to scrape.
-   Kubernetes service discovery is preferable to fixed Pod IPs because
    Pods are ephemeral.

## 5. Useful PromQL

``` promql
up
```

Target health: `1` means scrape succeeded; `0` means scrape failed.

``` promql
rate(http_requests_total[5m])
```

Per-second average increase of a counter over five minutes.

``` promql
sum by (status) (rate(http_requests_total[5m]))
```

Request rate grouped by status label.

``` promql
increase(http_requests_total[1h])
```

Estimated counter increase over one hour.

``` promql
histogram_quantile(
  0.95,
  sum by (le) (rate(http_request_duration_seconds_bucket[5m]))
)
```

Approximate 95th percentile latency from a histogram.

**Remember:** Apply `rate()` to counters before aggregating them. Use a
range window long enough to include multiple scrapes.

## 6. Alerting

-   **Alerting rule:** PromQL expression that defines a condition.
-   `for`: Condition must remain true for this duration before the alert
    fires.
-   **Pending:** Condition is true but the `for` duration has not
    elapsed.
-   **Firing:** Condition has remained true for the required duration.
-   **Resolved/Inactive:** Condition is no longer true.
-   **Alertmanager:** Receives alerts and handles grouping, routing,
    silencing, inhibition and notifications.
-   Prometheus evaluates alert rules; Alertmanager does not evaluate
    PromQL.

Example:

``` yaml
groups:
  - name: api-alerts
    rules:
      - alert: ProductAPIDown
        expr: up{job="product-api"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: Product API scrape is failing
```

A firing alert does not guarantee a notification was delivered. Check
Prometheus rule evaluation, Alertmanager connectivity, routing and
receiver logs.

## 7. Prometheus with Kubernetes and this project

-   FastAPI exposes application metrics at `/metrics` using
    `prometheus-client`.
-   Prometheus scrapes the API through a Kubernetes Service.
-   Node Exporter exposes host-level metrics.
-   kube-state-metrics exposes Kubernetes object state (for example
    Deployment/Pod status).
-   cAdvisor/container metrics provide container resource usage;
    availability and integration depend on the cluster setup.
-   Grafana uses Prometheus as a data source to build dashboards.
-   Helm manages the Prometheus installation and its configuration
    values.
-   If Argo CD manages the Helm release, change configuration in Git and
    let Argo CD sync it; avoid out-of-band Helm upgrades.

## 8. Common troubleshooting

  -----------------------------------------------------------------------
  Symptom                             Checks
  ----------------------------------- -----------------------------------
  Target is `DOWN`                    Prometheus **Status → Targets**;
                                      endpoint/path/port; DNS; Service
                                      selectors/endpoints; Pod readiness;
                                      NetworkPolicy; target logs

  Target missing                      Check `scrape_configs`, service
                                      discovery, namespace/label
                                      selectors and Prometheus
                                      configuration reload

  `up` is `0`                         Scrape error shown on Targets page;
                                      check connection refused, timeout,
                                      404, TLS/auth or wrong port

  No application metrics              Request `/metrics` directly;
                                      confirm instrumentation and that
                                      the app image was
                                      rebuilt/redeployed

  PromQL returns no data              Verify metric name/labels, time
                                      range, target health and whether
                                      requests have generated samples

  Alert does not fire                 Check **Alerts/Rules**, expression
                                      result, labels and `for` duration;
                                      ensure rule file is loaded

  Alert fires but no notification     Check Prometheus Alertmanager
                                      target, Alertmanager status/config,
                                      route match, receiver URL and
                                      receiver logs

  Pod is restarting / OOMKilled       `kubectl describe pod`,
                                      `kubectl logs --previous`, resource
                                      requests/limits and events

  Prometheus storage fills up         Check retention, scrape interval,
                                      cardinality and persistent-volume
                                      capacity
  -----------------------------------------------------------------------

Useful commands:

``` bash
kubectl get pods,svc,endpoints -n devops-learning
kubectl describe pod <pod-name> -n devops-learning
kubectl logs <pod-name> -n devops-learning
helm list -n devops-learning
helm get values prometheus -n devops-learning
```

## 9. Common questions

**Q: Is Prometheus push-based or pull-based?**\
A: Primarily pull-based. It scrapes metrics endpoints. Pushgateway is
available for certain short-lived batch jobs.

**Q: What is an exporter?**\
A: A service that exposes metrics in Prometheus format for Prometheus to
scrape.

**Q: What is the difference between Counter and Gauge?**\
A: A Counter only increases (except reset); a Gauge can increase or
decrease.

**Q: What is PromQL?**\
A: Prometheus' query language for selecting, filtering and aggregating
time-series data.

**Q: Prometheus vs Grafana?**\
A: Prometheus collects/stores metrics and supports queries/alert rules.
Grafana visualizes data from Prometheus and other data sources.

**Q: Prometheus vs Alertmanager?**\
A: Prometheus evaluates alert rules and sends alert events. Alertmanager
groups, routes, silences and delivers notifications.

**Q: Why avoid high-cardinality labels?**\
A: They create many unique time series, increasing memory, storage and
query costs.

**Q: What does `up == 0` mean?**\
A: Prometheus knows the target but its latest scrape failed. A missing
target is a different discovery/configuration issue.

**Q: How do you monitor a FastAPI application?**\
A: Instrument it with a Prometheus client, expose `/metrics`, configure
a scrape job/service discovery, then query and visualize the metrics.

## Quick revision

-   Prometheus = metrics collection, TSDB, PromQL and alert-rule
    evaluation.
-   Default metrics path = `/metrics`.
-   `up = 1` means scrape successful; `up = 0` means scrape failed.
-   Counter → `rate()` / `increase()`; Gauge → current value.
-   Alertmanager handles notifications, not rule evaluation.
-   Watch label cardinality and storage retention.
