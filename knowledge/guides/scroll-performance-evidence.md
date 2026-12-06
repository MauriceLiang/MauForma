# Scroll performance evidence

Use the actual page on a representative device. The sampler records requestAnimationFrame intervals during document scrolling, observed long tasks, resource timing bytes, stage-local progress values and overflow, at a chosen viewport. These are observations, not FPS certification, physical GPU benchmarks or visual approval; headless software rendering may differ materially from production. Do not compare across machines or browser configurations as if identical. Check touch, nested scroll containers, reverse travel, frame memory and real video decoding separately.

```bash
node verification/tools/audit_scroll_performance.mjs http://localhost:8000/laboratory/examples/creative-scenes/cinematic-product/ ./perf.json --width 1440 --height 900
```

Record hardware, engine, viewport, media policy and budget. Review p50/p95/max intervals and count of intervals above 50ms; long tasks and reported transfer/decoded bytes may be unsupported or incomplete. Fix actual regressions, recapture on matched conditions, and combine with visual screenshots and interaction checks. No universal performance threshold is imposed; agreed budgets are application-specific. Use the actual rendered project for delivery.
