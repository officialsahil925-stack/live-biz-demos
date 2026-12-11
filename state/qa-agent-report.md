# Autonomous QA Test Agent Report (2026-12-11 15:40 UTC)
- Base URL: https://officialsahil925-stack.github.io/live-biz-demos/
- Summary: 32 PASS | 1 WARN | 2 FAIL

## FAIL (Must Fix Now)
- [FAIL] Broken ref in demos/drive-shine/expert/index.html: '${cfg.logo}?v=5' -> 'demos/drive-shine/expert/${cfg.logo}' not found.
- [FAIL] Broken ref in demos/drive-shine/expert/index.html: '${u}?v=5' -> 'demos/drive-shine/expert/${u}' not found.

## WARN (Review)
- [WARN] Duplicate folders: both 'drive-shine/' and 'demos/drive-shine/' exist -> check which serves live site vs assets.

## PASS (Verified Working)
- [PASS] PIXABAY_API_KEY secret is configured.
- [PASS] .github/workflows/auto-assets.yml: PIXABAY_API_KEY wired cleanly.
- [PASS] Found drive-shine/assets/preview.html on disk.
- [PASS] Valid image: demos/drive-shine/assets/hero-bay.jpg (1024x768)
- [PASS] Valid image: demos/drive-shine/assets/hero-mobile.jpg (820x1024)
- [PASS] Valid image: demos/drive-shine/assets/car-bay.jpg (1024x768)
- [PASS] Valid image: demos/drive-shine/assets/bike-bay.jpg (1024x768)
- [PASS] Valid image: demos/drive-shine/assets/step-1-inspect.jpg (1024x768)
- [PASS] Valid image: demos/drive-shine/assets/step-2-mask.jpg (1024x768)
- [PASS] Valid image: demos/drive-shine/assets/step-3-polish.jpg (1024x768)
- [PASS] Valid image: demos/drive-shine/assets/step-4-handover.jpg (1024x768)
- [PASS] Valid image: demos/drive-shine/assets/social-banner.jpg (1200x630)
- [PASS] Valid image: drive-shine/assets/hero-bay.jpg (1024x768)
- [PASS] Valid image: drive-shine/assets/hero-mobile.jpg (820x1024)
- [PASS] Valid image: drive-shine/assets/car-bay.jpg (1024x768)
- [PASS] Valid image: drive-shine/assets/bike-bay.jpg (1024x768)
- [PASS] Valid image: drive-shine/assets/step-1-inspect.jpg (1024x768)
- [PASS] Valid image: drive-shine/assets/step-2-mask.jpg (1024x768)
- [PASS] Valid image: drive-shine/assets/step-3-polish.jpg (1024x768)
- [PASS] Valid image: drive-shine/assets/step-4-handover.jpg (1024x768)
- [PASS] Valid image: drive-shine/assets/social-banner.jpg (1200x630)
- [PASS] Live OK (200): https://officialsahil925-stack.github.io/live-biz-demos/
- [PASS] Live OK (200): https://officialsahil925-stack.github.io/live-biz-demos/demos/drive-shine/assets/preview.html
- [PASS] Live OK (200): https://officialsahil925-stack.github.io/live-biz-demos/demos/drive-shine/expert/index.html
- [PASS] Live OK (200): https://officialsahil925-stack.github.io/live-biz-demos/demos/drive-shine/index.html