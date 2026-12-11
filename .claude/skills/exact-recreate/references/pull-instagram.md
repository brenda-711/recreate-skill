# Pulling IG reels (what worked on 12-10)

Use Brenda's Chrome (claude-in-chrome), one tab on instagram.com.

1. Shortcode to media pk: base64 alphabet `A-Za-z0-9-_`; pk = fold `pk*64 + index(char)` over the shortcode (BigInt).
2. In-page fetch per reel: `fetch('/api/v1/media/'+pk+'/info/', {headers: {'x-ig-app-id': '936619743392459'}, credentials: 'include'})`,
   take `items[0].video_versions[0].url` (progressive mp4 with audio) and fetch it to a Blob.
3. Return only metadata from javascript_tool (code, size, duration, caption, music title). Never return CDN URLs
   or ids: the tool blocks query-string and cookie data.
4. Download all reels as ONE file: a Blob of `JSON.stringify([{code,size}...]) + '\n'` followed by the mp4 blobs,
   via an `<a download>` click. Then `scripts/split_bundle.py ~/Downloads/<bundle> <kit>/ref`.
5. Chrome blocks a second automatic download from the same page. If only one lands, ask Brenda to allow multiple
   downloads for instagram.com. If it still fails, the tab may be stale: open a fresh tab and retry.
   Never route around the block another way.

Also see dani-recreate `references/pull-source.md` (network-request method, logged-out profile scan).
