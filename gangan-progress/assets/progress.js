/* 敢敢进度条 · standalone Canvas 2D renderer. No network or external fonts. */
(function installProgress(global) {
  'use strict';
  const styles = {
    A01:'直线滑轨', A02:'胶囊包边', A03:'分段断点', A04:'节点圆环', A05:'大胶囊填充',
    A06:'波浪分页', A07:'转角路径', A08:'双层卡片', A09:'极简下划线', A10:'里程碑节点',
    B01:'经典双段', B02:'圆角描边', B03:'分段模块', B04:'滑块节点', B05:'波浪填充',
    B06:'对勾步骤', B07:'箭头接力', B08:'条纹加载', B09:'下划线标签', B10:'数字节点'
  };
  const defaults = {style:'A01', labels:['杨敢敢Go','文科生','AI博主','小白教程'], seconds:12, color:'#56A632'};
  const pi = Math.PI, tau = 2*pi, sin = Math.sin, cos = Math.cos;
  const clamp = (x, a=0, b=1) => Math.max(a, Math.min(b, x));
  const mix = (a,b,t) => a+(b-a)*t;
  const ease = t => { t = clamp(t); return t*t*(3-2*t); };
  const validColor = x => /^#[0-9a-f]{6}$/i.test(x);
  function blend(a,b,t) {
    return '#' + [1,3,5].map(i=>Math.round(mix(parseInt(a.slice(i,i+2),16),parseInt(b.slice(i,i+2),16),t)).toString(16).padStart(2,'0')).join('');
  }
  function contrast(hex) {
    const [r,g,b] = [1,3,5].map(i=>(parseInt(hex.slice(i,i+2),16)/255)**2.2);
    return 0.2126*r+0.7152*g+0.0722*b>0.46 ? '#14261c' : '#ffffff';
  }
  function normalize(input={}) {
    let style = String(input.style ?? defaults.style).trim().toUpperCase();
    style = Object.keys(styles).find(k=>k===style || styles[k]===style) || '';
    if (!style) throw Error('请选择 A01–A10 或 B01–B10。');
    const labels = input.labels ?? defaults.labels;
    if (!Array.isArray(labels) || labels.length<1 || labels.length>8 ||
        labels.some(s=>typeof s!=='string' || !s.trim() || /[\r\n]/.test(s))) throw Error('请填写 1 至 8 个非空的单行章节名。');
    const n = labels.length, durations = input.durations ?? Array(n).fill((input.seconds ?? defaults.seconds)/n);
    if (!Array.isArray(durations) || durations.length!==n || durations.some(v=>!Number.isFinite(v)||v<=0))
      throw Error('每章都需要一个大于 0 的秒数。');
    const seconds = durations.reduce((s,t)=>s+t,0), color = input.color ?? defaults.color;
    if (!Number.isFinite(seconds)) throw Error('时长无效。');
    if (!validColor(color)) throw Error('主色格式为 #RRGGBB。');
    const background = input.background ?? 'transparent';
    if (background!=='transparent' && !validColor(background)) throw Error('底色格式为 #RRGGBB 或 transparent。');
    return {style,labels:labels.map(s=>s.trim()),durations:[...durations],seconds,color,background};
  }
  const height = style => style[0]==='A' ? 312 : 164;
  const paths = new Map();
  // The mascot is drawn in local units with its feet at (0, 0).
  // Arm, feet, hair bow and blink have separate pivots and deterministic timing.
  function mascot(c,x,y,scale,t,lift=0) {
    const cocoa='#603923', cream='#fff6da', skin='#ffebcf', lime='#c5db48', moss='#789525';
    const beat=t*tau*1.72, hop=Math.abs(sin(beat))*2.3, sway=sin(beat)*.051;
    c.save(); c.translate(x, y-lift); c.scale(scale,scale); c.translate(0,-hop);
    c.lineJoin='round'; c.lineCap='round'; c.lineWidth=1.65;
    function p(d,f,stroke=cocoa,w=1.65) {
      if(!paths.has(d)) paths.set(d,new Path2D(d));
      const path=paths.get(d);
      if(f){c.fillStyle=f;c.fill(path);}
      if(stroke){c.lineWidth=w;c.strokeStyle=stroke;c.stroke(path);}
    }
    function e(x,y,rx,ry,fill,stroke='',w=1.5) {
      c.beginPath(); c.ellipse(x,y,rx,ry,0,0,tau);
      if(fill){c.fillStyle=fill;c.fill();}
      if(stroke){c.lineWidth=w;c.strokeStyle=stroke;c.stroke();}
    }
    for (const side of [-1,1]) {
      c.save();c.scale(side,1);c.translate(5,-13);c.rotate(.1+.32*sin(beat)*side);
      p('M-3 -2H3V9H-3Z',skin);
      p('M-4 7 Q-1 4 3 6 Q10 6 8 11 Q4 13 -4 11Z',moss);
      p('M-2 8L1 8',null,cream,1.4); c.restore();
    }
    c.rotate(sway);
    c.save(); c.translate(8,-34); c.rotate(.10+.27*sin(beat*.75));
    p('M0 1 Q9 -4 14 -11 C11 -15 15 -16 16 -14 C21 -20 25 -10 19 -8 Q14 1 4 6Z',skin);
    p('M-3 1L5 -5L10 3L2 8Z',cream);c.restore();
    p('M-8 -35 Q-17 -35 -19 -27 Q-19 -21 -13 -21 L-11 -25 Q-15 -26 -11 -29Z',skin);
    p('M-11 -28 Q-11 -34 -8 -37L9 -37L11 -25L-7 -20Z',cream);
    p('M-7 -36L-3 -36L-3 -30L5 -30L6 -36L9 -35L10 -25 C18 -13 11 -8 5 -10L0 -11 C-13 -6 -16 -15 -10 -23Z',lime);
    p('M-9 -14Q-6 -12 -1 -14M4 -14Q8 -12 10 -15M0 -12V-16',null,moss,1.7);
    p('M-4 -25Q2 -23 6 -25Q6 -18 1 -18Q-4 -18 -4 -25Z','#ebef8e','#89992c',1.2);
    e(-5,-29,1.5,1.5,'#fff'); e(7,-29,1.5,1.5,'#fff');
    e(-13,-24,3.5,3.2,skin,cocoa,1.3);
    c.translate(0,-37);c.rotate(-.095+sway*.73);
    // Double bun, wisps, face and sprout.
    p('M-19 -19 C-34 -12 -36 -24 -29 -28 C-33 -37 -20 -43 -14 -32 Q-7 -31 -12 -21Z','#8a5130');
    p('M-29 -27 Q-27 -34 -19 -33 M-24 -21 Q-27 -26 -21 -30',null,'#c28b57',2.3);
    p('M-27 -30Q-26 -34 -20 -35',null,cream,1.8);
    p('M18 -26 C22 -36 33 -29 30 -24 Q39 -16 27 -12 L18 -14Z','#945933');
    p('M-22 -12Q-32 -10 -26 -3Q-24 0 -23 -4M23 -14Q31 -8 26 -6',null,cocoa,2.2);
    p('M-23 -8 C-31 -19 -23 -30 -13 -31 C-8 -39 13 -35 19 -29 C28 -28 30 -16 23 -8 Q3 7 -23 -8Z','#80422b');
    e(-21,-9,4,4,skin,cocoa);e(22,-9,4,4,skin,cocoa);
    p('M-20 -14 Q-21 -22 -10 -24 Q3 -30 17 -21 Q23 -18 21 -11 C24 1 7 4 -1 3 C-13 3 -24 0 -20 -14Z',skin);
    p('M-22 -14Q-26 -25 -15 -29Q-8 -35 6 -32Q23 -31 23 -16L21 -11 Q13 -12 9 -22Q6 -15 -1 -15Q-4 -15 -3 -20 Q-8 -14 -14 -15Q-16 -15 -14 -19Q-19 -14 -19 -10Z','#88472d');
    p('M-17 -24Q-13 -28 -9 -27M-4 -29L0 -29M14 -26L17 -23',null,'#cd8656',2.6);
    e(-17,-21,1.5,1.5,cream);e(18,-20,1.5,1.5,cream);
    e(-14,-6,4.4,2.4,'#f6a184');e(15,-6,4.4,2.4,'#f6a184');
    const blink=(t+.35)%3.13<.105;
    for(const sx of [-8.5,9.5]){
      if(blink){e(sx,-9,3,.8,cocoa);continue;}
      e(sx,-10,3.25,4.45,'#502b21');e(sx+.8,-11.4,1.35,1.4,'white');e(sx-.7,-7.9,.75,.7,'#fcd292');
    }
    p('M-3 -7 Q1 -6 4 -7 Q3 2 -1 -2 Q-3 -3 -3 -7Z','#f27861',cocoa,1.25);
    p('M-2 -3Q0 -5 2 -3',null,'#ffb497',1);
    c.save(); c.translate(6,-33); c.rotate(.18*sin(beat+.45));
    p('M0 4 C-12 6 -11 -9 -2 -7 Q0 -6 2 -7 C11 -10 12 5 3 4Z','#d4e643');
    p('M-1 -6Q-4 -12 0 -12',null,cocoa,2);
    p('M0 -8Q7 -17 16 -8Q10 -4 0 -8Z','#a0c437');
    e(-5,-3,1.6,1.8,cream);c.restore();c.restore();
  }
  const font = size=>'700 '+size+'px "PingFang SC","Microsoft YaHei","Noto Sans CJK SC",system-ui,sans-serif';
  // Duration determines the time inside a chapter. Label widths determine its screen space.
  function layout(c, cfg) {
    const {style,labels,color,background} = cfg, n=labels.length, side=style==='A09';
    const base=style==='B07'?84:side?110:56;
    c.font=font(40);
    const widths=labels.map(s=>c.measureText(s).width);
    const desired=widths.map(w=>base+clamp(w,105,315));
    const total=desired.reduce((a,b)=>a+b,0);
    let x=22;
    const cells=desired.map((v,i)=>{
      const w=v*956/total, cell={i,x,w,m:x+w/2,end:x+w}; x+=w; return cell;
    });
    const size=Math.min(style[0]==='A'?40:37, ...cells.map(({w,i})=>{
      const room=side?Math.min(w*.33,75):0;
      const padding=style==='B07'?Math.min(66,w*.37):Math.min(34,w*.22);
      return 40*(w-room-padding)/Math.max(widths[i],1);
    }));
    c.font=font(size);
    const metrics=c.measureText('国Go');
    const dy=(metrics.actualBoundingBoxAscent-metrics.actualBoundingBoxDescent)/2;
    const white='#ffffff', on=contrast(color);
    const ink=blend(color,'#06160e',.755), pale=blend(color,white,.805), rim=blend(color,white,.38);
    const accent=blend(color,'#092410',.28);
    const sep=background==='transparent'?white:background;
    return {cells,n,size,dy,ink,pale,rim,on,accent,sep,white};
  }
  function draw(c,cfg,L,time) {
    const {style:id,labels,durations,seconds,color:C,background}=cfg;
    const {cells,n,size,dy,ink,pale,rim,on,accent,sep,white}=L;
    const H=height(id),W=1000, left=22, right=978, span=right-left;
    c.save(); c.setTransform(c.canvas.width/W,0,0,c.canvas.height/H,0,0);
    c.clearRect(0,0,W,H);
    if (background!=='transparent') { c.fillStyle=background; c.fillRect(0,0,W,H); }
    c.lineJoin='round'; c.lineCap='round'; c.textAlign='center'; c.textBaseline='alphabetic'; c.font=font(size);
    let k=0, start=0;
    while(k<n-1 && time+1e-9>=start+durations[k]) start+=durations[k++];
    const u=clamp((time-start)/durations[k]), a=cells[k], prev=cells[Math.max(k-1,0)], next=cells[Math.min(k+1,n-1)];
    const moving=a.x+a.w*u;
    const enter=k?ease(u/Math.min(.4,.32/durations[k])):1;
    const jump=sin(enter*pi), phase=tau*time;
    const scale=Math.min(1.47, .0087*Math.min(...cells.map(d=>d.w)));
    const safe=x=>clamp(x, 35*scale+3, W-35*scale-3);
    const rider=(x,y,zoom=1,bounce=0)=>mascot(c,safe(x),y,scale*zoom,time,bounce);
    const rect=(x,y,w,h,r,f,s,lw=2)=>{
      if (w<=.001||h<=0) return;
      c.beginPath();c.roundRect(x,y,w,h,Math.min(w/2,h/2,r));
      if(f){c.fillStyle=f;c.fill();}
      if(s){c.lineWidth=lw;c.strokeStyle=s;c.stroke();}
    };
    const clip=(x,y,w,h,r,fn)=>{
      if(w<=0||h<=0)return;
      c.save();rect(x,y,w,h,r);c.clip();fn();c.restore();
    };
    function line(x,y,x2,y2,w,col) {
      if(Math.abs(x2-x)+Math.abs(y2-y)<.001)return;
      c.beginPath();c.moveTo(x,y);c.lineTo(x2,y2);c.lineWidth=w;c.strokeStyle=col;c.stroke();
    }
    function disc(x,y,r,f,s,w=4) {
      if(r<=0)return;
      c.beginPath();c.arc(x,y,r,0,tau);
      if(f){c.fillStyle=f;c.fill();}
      if(s){c.strokeStyle=s;c.lineWidth=w;c.stroke();}
    }
    function arc(x,y,r,p,col,w=4) {
      if(p<=0)return;
      c.beginPath();c.arc(x,y,r,-pi/2,-pi/2+tau*p);c.strokeStyle=col;c.lineWidth=w;c.stroke();
    }
    const word=(d,y,col=ink,dx=0)=>{
      c.fillStyle=col;c.fillText(labels[d.i],d.m+dx,y+dy);
    };
    const words=(y,hi=ink)=>cells.forEach(d=>word(d,y,d.i===k?hi:ink));
    function number(d,y,r,col) {
      c.save();c.font=font(r*1.25);c.fillStyle=col;
      c.fillText(String(d.i+1),d.m,y+c.measureText('1').actualBoundingBoxAscent/2);
      c.restore();
    }
    function track(y,h,offset=0,x=moving) {
      const w=span-2*offset;
      rect(left+offset,y-h/2,w,h,h,pale);
      rect(left+offset,y-h/2,clamp((x-left)/span)*w,h,h,C);
    }
    function tiles(y,h,r,mode) {
      clip(left,y,span,h,r,()=>{
        rect(left,y,span,h,r,pale);
        cells.slice(1).forEach(d=>line(d.x,y+h*.15,d.x,y+h*.85,3,sep));
        words(y+h/2);
        let x=mix(prev.x,a.x,enter), w=mix(prev.w,a.w,enter);
        if(mode==='fill'){x=left;w=moving-left;}
        if(mode==='stretch') {
          x=mix(prev.x,a.x,enter*enter);w=mix(prev.end,a.end,1-(1-enter)**2)-x;
        }
        const rr=mode==='round'?23:0;
        rect(x,y,w,h,rr,C);
        clip(x,y,w,h,rr,()=>cells.forEach(d=>word(d,y+h/2,on)));
      });
    }
    function curve(x0,x1,fn) {
      if(x1<=x0)return;
      const steps=Math.ceil((x1-x0)/4);
      c.beginPath();c.moveTo(x0,fn(x0));
      for(let i=1;i<=steps;i++){const x=mix(x0,x1,i/steps);c.lineTo(x,fn(x));}
    }
    const centers=(y,w,stop)=>{
      if(n===1){track(y,w);return;}
      const start=cells[0].m;
      line(start,y,cells[n-1].m,y,w,pale);line(start,y,stop,y,w,C);
    };
    switch(id) {
      case 'A01': {
        track(166,24,18);tiles(207,86,23,'round');
        const x=left+18+(moving-left)*(span-36)/span;
        disc(x,166,19,C);rider(x,155);break;
      }
      case 'A02': {
        rect(10,181,980,119,60,null,C,5);
        tiles(193,95,48,'slide');
        const x=mix(70,930,(moving-left)/span);
        disc(x,181,22,C,sep,5);rider(x,163);break;
      }
      case 'A03': {
        for(const d of cells){
          const x=d.x+11,w=d.w-22, f=clamp(k-d.i+u);
          rect(x,177,w,30,16,pale);
          rect(x,177,w*f,30,16,C);
        }
        const x=mix(prev.end-11,a.x+11,enter)+(a.w-22)*u;
        rider(x,177,1,21*jump);words(255);break;
      }
      case 'A04': {
        const travel=k===n-1?0:ease((u-.57)/.43);
        const x=mix(a.m,next.m,travel);
        track(187,18,6,k===n-1?mix(x,right,u):x);
        cells.forEach(d=>{
          const hit=d.i<=k, r=d.i===k?23+2*sin(pi*u):22;
          disc(d.m,187,r,hit?C:white,hit?C:rim,5);
          if(d.i===k)arc(d.m,187,r+7,u,C,3.5);
        });
        rider(x,160,.98,21*sin(travel*pi));words(257);break;
      }
      case 'A05': {
        tiles(186,110,55,'fill');rect(left,186,span,110,55,null,C,5);
        rider(moving,186);break;
      }
      case 'A06': {
        const top=x=>187-7*sin(tau*(x-left)/255-phase*.37);
        curve(left,right,top);
        for(let x=right;x>=left;x-=4)c.lineTo(x,top(x)+92);
        c.closePath();c.save();c.clip();rect(left,170,span,130,0,pale);
        const x=mix(prev.x,a.x,enter), w=mix(prev.w,a.w,enter);
        cells.forEach(d=>word(d,top(d.m)+46));
        rect(x,170,w,130,0,C);
        clip(x,170,w,130,0,()=>cells.forEach(d=>word(d,top(d.m)+46,on)));
        cells.slice(1).forEach(d=>line(d.x,172,d.x,295,3,sep));
        c.restore();
        rider(moving,top(safe(moving))+1,.98);break;
      }
      case 'A07': {
        const bend=n===1?500:cells[0].end;
        const route=x=>166+35*ease((x-bend+33)/66);
        const rail=(x,col)=>{
          if(x<=left)return;
          curve(left+12,Math.max(left+12.1,x-12),route);
          c.strokeStyle=col;c.lineWidth=25;c.stroke();
        };
        rail(right,pale);rail(moving,C);
        const x=clamp(moving,left+12,right-12);
        disc(x,route(x),19,C);rider(x,route(x)-10);words(254);break;
      }
      case 'A08': {
        track(157,21,10);rider(moving,148,.96);
        cells.forEach(d=>{
          const y=193-(d.i===k?6*jump:0), w=d.w-18, active=d.i===k;
          rect(d.x+9,y,w,106,22,active?C:pale);
          word(d,y+35,active?on:ink);
          rect(d.x+9+w*.14,y+70,w*.72,17,9,active?blend(C,on,.45):white);
          rect(d.x+9+w*.14,y+70,w*.72*clamp(k-d.i+u),17,9,active?on:rim);
        });break;
      }
      case 'A09': {
        // Reserve the icon's width only in the selected tab.
        const room=d=>Math.min(d.w*.33,75);
        const pos=d=>d.m-c.measureText(labels[d.i]).width/2-room(d)*.16;
        cells.forEach(d=>{
          const weight=(d.i===k?enter:0)+(d.i===prev.i?1-enter:0);
          const dx=room(d)*.5*weight;
          word(d,195,ink,dx);
          const w=d.w*.8-room(d)*weight;
          rect(d.m+dx-w/2,246,w,13,7,pale);
          if(d.i===k)rect(d.m+dx-w/2,246,w*u,13,7,C);
        });
        const s=Math.min(1.37,room(a)/61);
        mascot(c,mix(pos(prev),pos(a),ease((enter-.18)/.64)),220,s,time,84*jump);break;
      }
      case 'A10': {
        const x=mix(prev.m,a.m,enter);
        centers(187,10,x);
        cells.forEach(d=>{
          const r=30+(d.i===k?3*jump:0);
          const hit=d.i<=k;
          disc(d.m,187,r,hit?C:white,hit?C:rim,5);
          number(d,187,r,hit?on:accent);
          if(d.i===k)arc(d.m,187,38,u,C,3);
        });
        rider(x,155,.96,24*jump);words(261);break;
      }
      case 'B01': {
        track(32,20,12);
        cells.forEach(d=>{
          const active=d.i===k;
          rect(d.x+5,60,d.w-10,78,19,active?C:pale);word(d,99,active?on:ink);
        });break;
      }
      case 'B02': {
        rect(11,33,978,98,49,null,rim,3);
        tiles(44,76,38,'stretch');
        const trace=clamp(moving,left+38,right-38);
        line(left+38,33,trace,33,5,C);break;
      }
      case 'B03': {
        cells.forEach(d=>{
          const active=d.i===k, y=51-(active?9+6*jump:0);
          rect(d.x+6,y,d.w-12,69,20,active?C:pale);
          word(d,y+34,active?on:ink);
          if(active) {
            const w=(d.w-45)*u;
            rect(d.x+23,y+59,w,5,2.5,blend(C,on,.7));
          }
        });break;
      }
      case 'B04': {
        const x=clamp(moving,left+7,right-7);
        track(50,15,0);
        cells.forEach(d=>{
          const f=ease((Math.abs(x-d.m)-22)/29);
          disc(d.m,50,17*f,white,d.m<=moving?C:rim,5*f);
        });
        disc(x,50,20,white,C,8);
        words(112,accent);break;
      }
      case 'B05': {
        const wave=x=>66-10*cos((x-110)*tau/255-phase*.42)-4*sin(tau*x/480+phase*.19);
        clip(left,25,span,61,13,()=>{
          curve(left,right,wave);c.lineTo(right,88);c.lineTo(left,88);c.closePath();c.clip();
          rect(left,30,span,65,0,pale);rect(left,30,moving-left,65,0,blend(C,white,.25));
        });
        words(126);break;
      }
      case 'B06': {
        const done=time>=seconds-1e-8;
        centers(51,9,mix(a.m,next.m,ease((u-.65)/.35)));
        cells.forEach(d=>{
          const checked=d.i<k||done, focus=d.i===k;
          const last=done?1:(d.i===k-1?enter:1);
          const r=checked?28+3*sin(last*pi):23;
          disc(d.m,51,r,checked?C:white,checked?C:rim,5.5);
          if(checked) {
            const v=clamp(last*2), w=clamp(last*2-1);
            line(d.m-13,51,d.m-13+9*v,51+9*v,6.5,on);
            line(d.m-4,60,d.m-4+18*w,60-19*w,6.5,on);
          }else if(focus)arc(d.m,51,r,u,C,6.5);
        });
        words(121);break;
      }
      case 'B07': {
        cells.forEach(d=>{
          const active=k===d.i, x=d.x+2, r=d.end-2, tip=Math.min(29,d.w*.14);
          c.save(); c.translate(active?6*jump:0,0);
          c.beginPath();c.moveTo(x,43);c.lineTo(r-tip,43);c.lineTo(r,82);
          c.lineTo(r-tip,121);c.lineTo(x,121);c.lineTo(x+tip,82);c.closePath();
          c.clip();rect(x,43,d.w,78,0,active?C:pale);
          if(active){
            const px=d.x+(d.w+tip*2)*u-tip;
            c.fillStyle=blend(C,accent,.52);
            c.beginPath();c.moveTo(x,43);c.lineTo(px-tip,43);c.lineTo(px,82);
            c.lineTo(px-tip,121);c.lineTo(x,121);c.closePath();c.fill();
            c.beginPath();c.moveTo(px-tip,43);c.lineTo(px,82);c.lineTo(px-tip,121);
            c.strokeStyle=blend(C,on,.2);c.lineWidth=tip*.64;c.stroke();
          }
          word(d,82,active?on:ink,tip*.16);c.restore();
        });break;
      }
      case 'B08': {
        rect(left,32,span,47,24,blend(pale,white,.44),rim,3);
        clip(left,32,moving-left,47,24,()=>{
          rect(left,32,span,47,24,C);
          for(let x=-24+(time*58)%42;x<moving+40;x+=42)line(x,81,x+39,30,16,blend(C,on,.19));
        });
        words(119);break;
      }
      case 'B09': {
        cells.forEach(d=>{
          const active=d.i===k, w=d.w*.8, lineW=w*(.15+.85*u);
          word(d,66,active?accent:ink);
          rect(d.m-w/2,102,w,12,6,'#d7ded6');
          if(active)rect(d.m-lineW/2,102,lineW,12,6,C);
        });break;
      }
      case 'B10': {
        centers(50,9,mix(a.m,next.m,ease(u)));
        cells.forEach(d=>{
          const active=d.i===k, r=active?30+4*jump:28;
          if(active)disc(d.m,50,r+7*sin(pi*u),blend(C,white,.72));
          disc(d.m,50,r,d.i<=k?C:pale);
          number(d,50,r,d.i<=k?on:ink);
        });
        words(119);break;
      }
    }
    c.restore();return k;
  }
  function create(canvas,input={}) {
    const cfg=normalize(input), c=canvas.getContext('2d'), h=height(cfg.style);
    const width=input.width??1600;
    if(!Number.isInteger(width)||width<100||width>8192)throw Error('宽度范围为 100–8192 像素。');
    canvas.width=width;canvas.height=Math.round(width*h/2000)*2;
    canvas.style.aspectRatio='1000 / '+h;
    canvas.setAttribute('role','progressbar');
    canvas.setAttribute('aria-label',cfg.labels.join(' · '));
    canvas.setAttribute('aria-valuemin','0');canvas.setAttribute('aria-valuemax','100');
    const L=layout(c,cfg);
    let frame=0,t=0,chapter=0,origin=0,lastPercent=-1;
    function render(seconds) {
      t=clamp(seconds,0,cfg.seconds);chapter=draw(c,cfg,L,t);
      const value=Math.round(100*t/cfg.seconds);
      if(value!==lastPercent){canvas.setAttribute('aria-valuenow',String(value));lastPercent=value;}
    }
    const api={
      get time(){return t;}, get duration(){return cfg.seconds;}, get chapter(){return chapter;},
      get playing(){return !!frame;},
      seek(seconds){
        if(!Number.isFinite(seconds))throw Error('请输入有效秒数。');
        render(seconds);origin=performance.now()-1000*t;return api;
      },
      setProgress(value){return api.seek(clamp(value)*cfg.seconds);},
      pause(){cancelAnimationFrame(frame);frame=0;return api;},
      play(loop=false){
        api.pause();if(t>=cfg.seconds)api.seek(0);
        origin=performance.now()-t*1000;
        function tick(now) {
          const elapsed=Math.max(0,(now-origin)/1000);
          render(loop?elapsed%cfg.seconds:elapsed);
          frame=loop||t<cfg.seconds?requestAnimationFrame(tick):0;
        }
        frame=requestAnimationFrame(tick);return api;
      },
      destroy(){api.pause();c.clearRect(0,0,canvas.width,canvas.height);}
    };
    return api.seek(0);
  }
  // Exports contain only the renderer, normalized data and a transparent canvas.
  function html(input={},loop=true) {
    const cfg=normalize(input);
    const data=JSON.stringify({...cfg,width:input.width??1600}).replace(/</g,'\\u003c');
    return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+cfg.style+' · '+styles[cfg.style]+'</title>'+
      '<style>*{margin:0}body{min-height:100vh;display:grid;place-items:center}canvas{display:block;width:100%}</style>'+
      '<canvas id="progress"></canvas><script>('+installProgress.toString()+')(window);'+
      'window.bar=GanganProgress.create(document.getElementById("progress"),'+data+').play('+Boolean(loop)+');'+
      'addEventListener("keydown",e=>{if(e.code==="Space"){e.preventDefault();bar.playing?bar.pause():bar.play('+Boolean(loop)+')}});<\/script></html>';
  }
  global.GanganProgress={styles,defaults,normalize,height,create,html};
})(window);
