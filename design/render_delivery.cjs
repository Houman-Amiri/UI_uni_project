// Render independent SVGs using resvg; NODE_PATH must expose @resvg/resvg-js.
const fs = require('fs'), path = require('path');
const {Resvg} = require('@resvg/resvg-js');
const [,, manifestPath, fontDir] = process.argv;
const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
const fontFiles=['Lalezar-Regular.ttf','Vazirmatn-Regular.ttf','Vazirmatn-Bold.ttf'].map(f=>path.join(fontDir,f));
for(const job of manifest){
  const svg=fs.readFileSync(job.svg,'utf8');
  const r=new Resvg(svg,{fitTo:{mode:'zoom',value:job.scale},font:{fontFiles,loadSystemFonts:false}});
  fs.mkdirSync(path.dirname(job.png),{recursive:true});
  fs.writeFileSync(job.png,r.render().asPng());
}
console.log(`Rendered ${manifest.length} SVGs.`);
