// node render.js out.mp4                 whole video, four parts at once
// node render.js stills FOLDER 3.5 9 ... single frames as JPEG
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs'),path=require('path'),os=require('os');
(async()=>{
  const b=await chromium.launch(),FPS=30,K=4;
  const open=async()=>{const p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>{console.error(e.message);process.exit(1)});await p.goto('file://'+path.join(__dirname,'video.html'));await p.evaluate(()=>document.fonts.ready);return p};
  const jpg=async(p,t)=>Buffer.from((await p.evaluate(t=>window.frame(t),t)).split(',')[1],'base64');
  const [mode,...a]=process.argv.slice(2),p0=await open();
  if(mode=='stills'){const d=a.shift();for(const t of a)fs.writeFileSync(`${d}/f${String(t).padStart(5,'0')}.jpg`,await jpg(p0,+t))}
  else{
    const N=Math.round(await p0.evaluate('DUR')*FPS),tmp=fs.mkdtempSync(os.tmpdir()+'/ant-');
    await Promise.all([...Array(K).keys()].map(async k=>{
      const p=await open(),f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',FPS,'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-threads','1',`${tmp}/${k}.mp4`],{stdio:['pipe','inherit','inherit']});
      const end=new Promise(r=>f.on('close',r));
      for(let i=Math.floor(N*k/K);i<Math.floor(N*(k+1)/K);i++)if(!f.stdin.write(await jpg(p,i/FPS)))await new Promise(r=>f.stdin.once('drain',r));
      f.stdin.end();if(await end)throw Error('ffmpeg failed');
    }));
    fs.writeFileSync(tmp+'/l.txt',[...Array(K).keys()].map(k=>`file ${k}.mp4`).join('\n'));
    execFileSync('ffmpeg',['-y','-loglevel','error','-f','concat','-safe','0','-i',tmp+'/l.txt','-c','copy','-movflags','+faststart',mode]);console.log(N/FPS,'seconds');
  }
  await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
