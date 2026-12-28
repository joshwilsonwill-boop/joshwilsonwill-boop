# Instagram carousel safe area and publishing limits

Field note, Dec 28, 2026.

Rules that cost real rework when ignored:

- Render feed carousels at 1080x1350 (4:5). Other ratios get cropped by the feed, and the crop eats the top of the slide first.
- Keep titles at y>=230 and credits at y<=1110 on a 1350px tall slide. Text outside that band can look fine in the source file and still be cut on the live post.
- Put SWIPE on slide 1 only. Repeating it on every slide is noise.
- The Content Publishing API caps carousels at 10 items. The app allows more. An 11-slide API carousel fails with a generic server error that does not name the cap.
- Verify the live post full-frame after publishing, not the source file. Caption presence, crop and slide order are only proven on the published post.
- Decide music before publishing. Audio locks at publish for API posts, and library music cannot be added afterward.
