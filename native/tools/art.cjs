/* Original artwork -> VIC-II standard bitmap (BMM=1, MCM=0).
 * No emulated palette extensions. Search all 120 ink/paper pairs per cell.
 * Run with NODE_PATH pointing at pngjs 7, e.g. node tools/art.cjs 1 sheet.png.
 * Optional edge positions in pixels: left,middle,right top,row2,row3,row4,bottom
 */
const {PNG}=require('pngjs'), fs=require('fs'), path=require('path');
const rgb=['000000','ffffff','953e40','80d8cc','a54ba4','59b751','403499','e3ec83',
           'a46128','684710','ca706b','555555','828282','a2ed96','8077dc','b6b6b6']
  .map(s=>s.match(/../g).map(x=>parseInt(x,16)));
function vec(r,g,b){
  let y=.28*r+.56*g+.16*b;
  return [y,(r-y)*.60,(b-y)*.54];
}
const pal=rgb.map(c=>vec(...c));
function dist(a,b){return (a[0]-b[0])**2+(a[1]-b[1])**2+(a[2]-b[2])**2}
function sample(src,x0,y0,x1,y1){
  let r=0,g=0,b=0, sum=0;
  for(let y=Math.floor(y0);y<y1;y++) for(let x=Math.floor(x0);x<x1;x++){
    const w=(Math.min(x1,x+1)-Math.max(x0,x))*(Math.min(y1,y+1)-Math.max(y0,y));
    let i=4*(y*src.width+x);
    r+=w*src.data[i];g+=w*src.data[i+1];b+=w*src.data[i+2];sum+=w;
  }
  return [r/sum,g/sum,b/sum];
}
function pack(src,x0,y0,x1,y1){
  let snap=Buffer.alloc(5760), grid=[];
  const w=(x1-x0)/320,h=(y1-y0)/128;
  for(let y=0;y<128;y++)for(let x=0;x<320;x++){
    grid.push(sample(src,x0+w*x,y0+h*y,x0+w*(x+1),y0+h*(y+1)));
  }
  const ditherStrength=[];
  let px=grid.map((c,n)=>{
    const x=n%320, y=Math.floor(n/320);
    const adjacent=[x?grid[n-1]:c,x<319?grid[n+1]:c,y?grid[n-320]:c,y<127?grid[n+320]:c];
    // Deliberately avoid stippling silhouettes, eyes and fine architecture.
    const near=adjacent.map(p=>Math.abs(p[0]-c[0])*.28+Math.abs(p[1]-c[1])*.56+Math.abs(p[2]-c[2])*.16);
    const contrast=Math.min(1,near.reduce((a,b)=>a+b,0)/215);
    // Limit isolated dots in broad areas of flat sky as well as along edges.
    ditherStrength.push(.014+.023*Math.max(0,1-Math.abs(contrast-.28)*2.6));
    const sharp=c.map((v,k)=>{
      const detail=adjacent.reduce((t,p)=>t+v-p[k],0)*.092;
      return Math.max(0,Math.min(255,v+detail));
    });
    return vec(...sharp);
  });
  let ds = new Float64Array(64*16), mix = new Float64Array(64);
  for(let cell=0;cell<640;cell++){
    let at=(cell%40)*8+Math.floor(cell/40)*2560;
    let p=Array.from({length:64},(_,i)=>px[at+(i>>3)*320+i%8]);
    for(let i=0;i<64;i++)for(let c=0;c<16;c++)ds[c*64+i]=dist(p[i],pal[c]);
    let best=Infinity,ink,paper;
    for(let a=0;a<15;a++)for(let b=a+1;b<16;b++){
      let pa=pal[a], pb=pal[b], len=dist(pa,pb),err=0;
      for(let i=0;i<64;i++){
        const da=ds[a*64+i],db=ds[b*64+i],u=Math.max(0,Math.min(1,.5+(da-db)/(2*len)));
        const miss=da-u*(da-db+len-u*len);
        err+=.62*Math.min(da,db)+.38*miss;
        if(err>=best)break;
      }
      if(err<best){paper=a;ink=b;best=err}
    }
    if(pal[paper][0]>pal[ink][0])[ink,paper]=[paper,ink];
    snap[5120+cell]=(ink<<4)|paper;
    for(let i=0;i<64;i++){
      const frac=.5+(ds[paper*64+i]-ds[ink*64+i])/(2*dist(pal[paper],pal[ink]));
      const x=i%8,y=i>>3;
      const dither=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5][(x&3)+4*(y&3)];
      if(frac>.5+(dither-7.5)*ditherStrength[at+y*320+x])snap[cell*8+y]|=128>>x;
    }
  }
  return snap;
}
function gallery(ids,col,zoom,outfile){
  const dst=new PNG({width: (320+4)*col*zoom,height:(128+4)*Math.ceil(ids.length/col)*zoom});
  dst.data.fill(0);
  for(let i=3;i<dst.data.length;i+=4)dst.data[i]=255;
  ids.forEach((id,k)=>{
    const raw=fs.readFileSync(file(id));
    for(let y=0;y<128;y++)for(let x=0;x<320;x++){
      const c=(y>>3)*40+(x>>3);
      const index=raw[5120+c]>>(raw[8*c+y%8]&(128>>(x%8))?4:0)&15;
      for(let v=0;v<zoom;v++)for(let u=0;u<zoom;u++){
        const j=4*((zoom*(Math.floor(k/col)*132+y+2)+v)*dst.width+zoom*((k%col)*324+x+2)+u);
        for(let l=0;l<3;l++)dst.data[j+l]=rgb[index][l];
      }
    }
  });
  fs.writeFileSync(outfile, PNG.sync.write(dst));
}
function file(id){return path.join(__dirname,'..','art',('0'+id).slice(-2)+'.vic')}
const [page,filename,xEdges,yEdges]=process.argv.slice(2);
if(page==='gallery')gallery(Array.from({length:40},(_,i)=>i+1),4,1,filename);
else {
  const src=PNG.sync.read(fs.readFileSync(filename));
  const X=xEdges?xEdges.split(',').map(Number):[0,src.width/2,src.width];
  const Y=yEdges?yEdges.split(',').map(Number):[0,1,2,3,4].map(i=>i*src.height/4);
  console.log(src.width,src.height,X,Y);
  const ids=[];
  for(let i=0;i<8;i++){
    let id=(Number(page)-1)*8+i+1,r=i>>1,c=i%2;
    const snap=pack(src,X[c]+4,Y[r]+4,X[c+1]-4,Y[r+1]-4);
    fs.writeFileSync(file(id),snap);ids.push(id);
  }
  gallery(ids,2,2,'view'+page+'.png');
}
