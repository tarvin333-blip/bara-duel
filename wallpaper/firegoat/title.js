const {chromium}=require('playwright'),fs=require('fs');(async()=>{
const u='data:font/woff2;base64,'+fs.readFileSync(__dirname+'/src/srisakdi-thai-700-normal.woff2').toString('base64');
const st=(x)=>`<path transform="translate(${x},0)" d="M0-13 L1.6-3.2 L6-6 L3.2-1.6 L13 0 L3.2 1.6 L6 6 L1.6 3.2 L0 13 L-1.6 3.2 L-6 6 L-3.2 1.6 L-13 0 L-3.2-1.6 L-6-6 L-1.6-3.2Z"/>`;
const ln=(a,b)=>`<path d="M${a} 0 L${b} -1.3 L${b} 1.3Z"/>`;
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1125,height:230},deviceScaleFactor:2});
await p.setContent(`<style>@font-face{font-family:q;src:url(${u})}body{margin:0;background:#000}</style><svg width=1125 height=230 fill="#fff" style="font-family:q" text-anchor="middle"><text x=562 y=98 font-size=88>ดูดวงฟรี</text><text x=562 y=182 font-size=60>กับกระทรวงเวทมนตร์</text><g transform="translate(562,76)">${st(-172)}${st(172)}${ln(-285,-192)}${ln(285,192)}</g></svg>`);
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:__dirname+'/src/title.png'});await b.close()})()
