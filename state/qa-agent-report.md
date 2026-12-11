# Autonomous QA Test Agent Report (2026-12-11 14:36 UTC)
- Base URL: https://officialsahil925-stack.github.io/live-biz-demos/
- Summary: 19 PASS | 1 WARN | 3 FAIL

## FAIL (Must Fix Now)
- [FAIL] Live HTTP 404: https://officialsahil925-stack.github.io/live-biz-demos/drive-shine/assets/preview.html (local_exists=True)
- [FAIL] Live HTTP 404: https://officialsahil925-stack.github.io/live-biz-demos/layout_editorial.html (local_exists=True)
- [FAIL] Live HTTP 404: https://officialsahil925-stack.github.io/live-biz-demos/layout_showcase.html (local_exists=True)

## WARN (Review)
- [WARN] Duplicate folders: both 'drive-shine/' and 'demos/drive-shine/' exist -> check which serves live site vs assets.

## PASS (Verified Working)
- [PASS] PIXABAY_API_KEY secret is configured.
- [PASS] .github/workflows/auto-assets.yml: PIXABAY_API_KEY wired cleanly.
- [PASS] Found drive-shine/assets/preview.html on disk.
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
- [PASS] Live OK (200): https://officialsahil925-stack.github.io/live-biz-demos/demos/drive-shine/expert/index.html
- [PASS] Live OK (200): https://officialsahil925-stack.github.io/live-biz-demos/demos/drive-shine/index.html
- [PASS] Live OK (200): https://officialsahil925-stack.github.io/live-biz-demos/demos/drive-shine/professional/index.html
- [PASS] Live OK (200): https://officialsahil925-stack.github.io/live-biz-demos/demos/drive-shine/world-class/index.html
- [PASS] Live OK (200): https://officialsahil925-stack.github.io/live-biz-demos/drive-shine/index.html
- [PASS] Live OK (200): https://officialsahil925-stack.github.io/live-biz-demos/index.html