// Look at image-search results before designing anything (principles only, never copy; pictures stay out of the repo).
// node tools/look_refs.js <out dir outside the repo> "귀여운 카피바라 3D 캐릭터" ["another search" ...]
const {chromium} = require('playwright');
(async () => {
  const [out, ...words] = process.argv.slice(2);
  require('fs').mkdirSync(out, {recursive: true});
  const b = await chromium.launch();
  for (const [i, w] of words.entries()) {   // one at a time: together, many pictures stay grey
    const p = await b.newPage({viewport: {width: 1200, height: 1300}, locale: 'ko-KR'});
    try {
      await p.goto('https://search.naver.com/search.naver?where=image&query=' + encodeURIComponent(w), {timeout: 40000, waitUntil: 'domcontentloaded'});
      await p.waitForTimeout(4000);
      await p.screenshot({path: `${out}/ref_${i + 1}.jpg`, type: 'jpeg', quality: 75});
      console.log(`${out}/ref_${i + 1}.jpg`, w);
    } catch (e) { console.log('failed', w, e.message.slice(0, 120)); }
    await p.close();
  }
  await b.close();
})();
