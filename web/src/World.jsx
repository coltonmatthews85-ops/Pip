import React,{useEffect,useRef} from "react";
import * as THREE from "three";
import {createPipDragon} from "./PipDragon.js";
const API=import.meta.env.VITE_PIP_API||"";
const INK="#2a2338";
function asphaltTexture(){
 const c=document.createElement("canvas");c.width=512;c.height=512;const x=c.getContext("2d");x.fillStyle="#77777a";x.fillRect(0,0,512,512);
 let seed=173;const rand=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};
 for(let i=0;i<18000;i++){const v=rand()>.5?255:25;x.fillStyle=`rgba(${v},${v},${v},${rand()*.12})`;const s=.4+rand()*1.8;x.fillRect(rand()*512,rand()*512,s,s)}
 x.strokeStyle="#4d4c50";x.globalAlpha=.28;x.lineWidth=1.5;for(let i=0;i<12;i++){const sx=rand()*512,sy=rand()*512;x.beginPath();x.moveTo(sx,sy);x.lineTo(sx+rand()*24-12,sy+rand()*18);x.lineTo(sx+rand()*36-18,sy+rand()*36);x.stroke()}x.globalAlpha=1;
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(2,14);t.anisotropy=8;return t;
}
function mat(color,roughness=1){return new THREE.MeshStandardMaterial({color,roughness,flatShading:true})}
function box(g,x,y,z,w,h,d,color,material){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),material||mat(color));m.position.set(x,y,z);g.add(m);return m}
function ink(mesh,thresholdAngle=22){const edges=new THREE.EdgesGeometry(mesh.geometry,thresholdAngle);const line=new THREE.LineSegments(edges,new THREE.LineBasicMaterial({color:INK,transparent:true,opacity:.92}));line.renderOrder=3;mesh.add(line);return mesh}
function dither(material){
 material.onBeforeCompile=shader=>{
  shader.fragmentShader=shader.fragmentShader.replace("#include <dithering_fragment>",`#include <dithering_fragment>
    vec2 cell=mod(floor(gl_FragCoord.xy),4.0);
    float bayer=mod(cell.x*2.0+cell.y*3.0+mod(cell.x*cell.y,2.0)*4.0,16.0)/16.0;
    float luminance=dot(gl_FragColor.rgb,vec3(0.299,0.587,0.114));
    if(luminance<0.46&&bayer>luminance*1.65)gl_FragColor.rgb*=0.88;`);
 };
 material.customProgramCacheKey=()=>"pip-ordered-dither-safe-v2";
 material.needsUpdate=true;return material;
}
function facadeTexture(name,base,accent,kind){
 const c=document.createElement("canvas");c.width=512;c.height=512;const x=c.getContext("2d");
 x.fillStyle=base;x.fillRect(0,0,512,512);
 if(kind==="brick"){x.strokeStyle="#6f514a55";x.lineWidth=4;for(let y=18;y<512;y+=32){x.beginPath();x.moveTo(0,y);x.lineTo(512,y);x.stroke();for(let xx=(y/32%2)*42;xx<512;xx+=84){x.beginPath();x.moveTo(xx,y-32);x.lineTo(xx,y);x.stroke()}}}
 else{for(let y=18;y<512;y+=24){x.fillStyle="#ffffff22";x.fillRect(0,y,512,3);x.fillStyle="#352c3430";x.fillRect(0,y+4,512,2)}}
 x.fillStyle=accent;x.fillRect(24,25,464,12);
 // upper windows
 for(const px of [45,278]){x.fillStyle="#352d3b";x.fillRect(px,85,165,150);x.fillStyle="#9bb7b4";x.fillRect(px+8,93,149,134);x.fillStyle="#f8dfb4";x.fillRect(px+78,93,7,134);x.fillRect(px+8,155,149,6);x.fillStyle="#ffffff55";x.fillRect(px+15,100,45,8)}
 // awning and storefront
 x.fillStyle=accent;x.fillRect(18,258,476,44);for(let i=0;i<8;i++){x.fillStyle=i%2?"#fbf2e1":"#2a2338";x.fillRect(18+i*59.5,258,29,44)}
 x.fillStyle="#342d3b";x.fillRect(42,316,260,174);x.fillStyle="#9bb7b4";x.fillRect(52,326,240,154);x.fillStyle="#f6dfb7";x.fillRect(166,326,8,154);
 x.fillStyle="#4b3a40";x.fillRect(330,320,132,190);x.fillStyle="#b8c6b5";x.fillRect(340,330,112,170);
 x.fillStyle="#f2b05e";x.fillRect(355,390,14,28);
 x.fillStyle="#2a2338";x.font="bold 25px sans-serif";x.fillText(name.toUpperCase(),32,55);
 const tex=new THREE.CanvasTexture(c);tex.colorSpace=THREE.SRGBColorSpace;tex.anisotropy=4;return tex;
}
function shop(scene,x,z,name,base,accent,kind,colliders){
 const g=new THREE.Group();g.position.set(x,0,z);scene.add(g);
 const side=dither(mat(base)),trim=dither(mat(accent)),glass=new THREE.MeshStandardMaterial({color:"#9bb7b4",roughness:.25,transparent:true,opacity:.62});
 const wall=(px,py,pz,w,h,d,m=side)=>{const o=box(g,px,py,pz,w,h,d,"#ffffff",m);ink(o);return o};
 wall(0,2.9,1.18,6,5.8,.18);wall(-2.91,2.9,0,.18,5.8,2.5);wall(2.91,2.9,0,.18,5.8,2.5);
 wall(-2.05,2.9,-1.18,1.9,5.8,.18);wall(2.05,2.9,-1.18,1.9,5.8,.18);wall(0,5.65,-1.18,2.2,.3,.18,trim);
 const roof=box(g,0,5.82,0,6.05,.22,2.65,accent,trim);ink(roof);
 const floor=box(g,0,.055,0,5.8,.1,2.35,"#e8d9c1",dither(mat("#e8d9c1")));ink(floor);
 for(const px of[-2.05,2.05]){const pane=box(g,px,3.45,-1.29,1.55,1.8,.035,"#ffffff",glass);ink(pane);box(g,px,4.38,-1.32,1.65,.1,.08,accent);box(g,px,2.52,-1.32,1.65,.1,.08,accent)}
 const sign=box(g,0,6.35,-1.42,3.8,.62,.16,accent,trim);ink(sign);
 const light=new THREE.PointLight("#ffe0b5",1.05,10,2);light.position.set(0,4.4,0);g.add(light);
 const counter=box(g,1.65,.68,.35,1.3,1.15,.68,"#b4a18a",dither(mat("#b4a18a")));ink(counter);
 const counterTop=box(g,1.65,1.28,.35,1.42,.12,.78,"#f7edda",dither(mat("#f7edda")));ink(counterTop);
 for(const px of[-2.25,2.25]){const shelf=box(g,px,2.05,.62,.48,2.1,.28,accent,dither(mat(accent)));ink(shelf)}
 const lower=name.toLowerCase();
 if(lower.includes("café")||lower.includes("cafe")){for(const px of[-1.8,1.8]){const table=box(g,px,.82,-.12,.92,.12,.78,"#d58f70",dither(mat("#d58f70")));ink(table);box(g,px,.42,-.12,.12,.72,.12,"#514650")}}
 else if(lower.includes("flower")){for(let i=0;i<5;i++){const pot=box(g,-1.8+i*.9,.35,.72,.32,.36,.32,"#c58c70");ink(pot);const bloom=box(g,-1.8+i*.9,.72,.72,.2,.38,.2,i%2?"#d58f9a":"#e8bd82");ink(bloom)}}
 else if(lower.includes("art")){for(let i=0;i<3;i++){const canvas=box(g,-1.65+i*1.65,2.55,.98,.82,.95,.08,["#e8bd82","#9bb7a4","#d58f9a"][i]);ink(canvas)}}
 else{for(let i=0;i<3;i++){const color=["#e8bd82","#9bb7a4","#d58f9a"][i],display=box(g,-1+i,1.08,.72,.4,.38,.28,color,dither(mat(color)));ink(display)}}
 box(g,-2.2,.98,-1.58,1.15,.22,.38,"#73534b");for(let i=0;i<5;i++)box(g,-2.62+i*.2,1.24,-1.6,.11,.32,.11,i%2?"#829c75":"#c28b75");box(g,2.65,3.3,-1.48,.16,.38,.16,"#f2b05e");
 if(colliders){const solid=(a,b,c,d)=>colliders.push({minX:a+x,maxX:b+x,minZ:c+z,maxZ:d+z});
  solid(-3,-2.82,-1.25,1.25);solid(2.82,3,-1.25,1.25);solid(-2.82,2.82,1.08,1.28);solid(-2.82,-1.1,-1.28,-1.08);solid(1.1,2.82,-1.28,-1.08);
  solid(.95,2.35,.02,.72);solid(-2.5,-2,.48,.8);solid(2,2.5,.48,.8);solid(-2.8,-1.6,-1.85,-1.3);
  if(lower.includes("café")||lower.includes("cafe")){solid(-2.25,-1.35,-.55,.25);solid(1.35,2.25,-.55,.25)}
  else if(lower.includes("flower")){for(let i=0;i<5;i++)solid(-1.96+i*.9,-1.64+i*.9,.54,.9)}
  else{for(let i=0;i<3;i++)solid(-1.2+i*.8,-.8+i*.8,.56,.88)}
  
 }
 return g;
}
function vending(scene,x,z,color){
 box(scene,x,1.12,z,.95,2.24,.8,"#46545d");box(scene,x,1.2,z-.42,.7,1.38,.05,color);
 for(let r=0;r<3;r++)for(let c=0;c<3;c++)box(scene,x-.22+c*.21,.75+r*.28,z-.47,.12,.16,.035,["#e9c779","#9bb7a4","#d58d70"][(r+c)%3]);
 box(scene,x+.28,.35,z-.47,.18,.12,.04,"#252b32");box(scene,x,2.32,z,.72,.08,.08,"#f2b05e");
}
function pole(scene,x,z){box(scene,x,3.4,z,.2,6.8,.2,"#514650");box(scene,x,6.7,z,.18,.18,2.2,"#514650");box(scene,x+.72,6.55,z,.12,.12,.12,"#f2b05e")}
function wire(scene,a,b,c){const curve=new THREE.QuadraticBezierCurve3(new THREE.Vector3(...a),new THREE.Vector3(...b),new THREE.Vector3(...c));scene.add(new THREE.Mesh(new THREE.TubeGeometry(curve,24,.025,5,false),dither(mat("#4c4149"))))}
function findPath(start,goal,colliders){
 const step=1,dirs=[[1,0],[-1,0],[0,1],[0,-1]];
 const cell=(p)=>({x:Math.round(p.x/step),z:Math.round(p.z/step)});
 const key=(x,z)=>x+","+z;
 const blocked=(x,z)=>{
  const px=x*step,pz=z*step,plaza=pz<-35&&pz>-51;
  if(px<-15||px>(plaza?49:15)||pz<-98||pz>8)return true;
  return colliders.some(b=>px>b.minX-.52&&px<b.maxX+.52&&pz>b.minZ-.52&&pz<b.maxZ+.52);
 };
 const nearest=(origin)=>{
  if(!blocked(origin.x,origin.z))return origin;
  for(let r=1;r<=4;r++)for(let dx=-r;dx<=r;dx++)for(let dz=-r;dz<=r;dz++){
   if(Math.abs(dx)+Math.abs(dz)!==r)continue;
   const c={x:origin.x+dx,z:origin.z+dz};if(!blocked(c.x,c.z))return c;
  }
  return null;
 };
 const from=nearest(cell(start)),to=nearest(cell(goal));if(!from||!to)return [];
 if(from.x===to.x&&from.z===to.z)return [];
 const queue=[from],came=new Map([[key(from.x,from.z),null]]);let head=0,found=false;
 while(head<queue.length&&queue.length<12000){
  const current=queue[head++];if(current.x===to.x&&current.z===to.z){found=true;break}
  for(const [dx,dz] of dirs){const nx=current.x+dx,nz=current.z+dz,k=key(nx,nz);if(came.has(k)||blocked(nx,nz))continue;came.set(k,key(current.x,current.z));queue.push({x:nx,z:nz})}
 }
 if(!found)return [];
 const route=[];let cursor=key(to.x,to.z),originKey=key(from.x,from.z);
 while(cursor&&cursor!==originKey){const [x,z]=cursor.split(",").map(Number);route.push(new THREE.Vector3(x*step,0,z*step));cursor=came.get(cursor)}
 route.reverse();return route;
}
export default function World({world}){
 const host=useRef(null);
 useEffect(()=>{
  const el=host.current,scene=new THREE.Scene();scene.background=new THREE.Color("#a9c5d2");scene.fog=new THREE.FogExp2("#a9c5d2",.012);
  const camera=new THREE.PerspectiveCamera(72,1,.1,180);const visitorPosition=new THREE.Vector3(0,1.62,9);camera.position.copy(visitorPosition);let yaw=0,pitch=0,cameraMode="first";
  const renderer=new THREE.WebGLRenderer({antialias:false,alpha:false,powerPreference:"high-performance"});renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.5));renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.setClearColor("#a9c5d2",1);renderer.domElement.style.touchAction="none";el.appendChild(renderer.domElement);
  scene.add(new THREE.HemisphereLight("#f7ead7","#66727a",2));const sun=new THREE.DirectionalLight("#ffe2b8",2.1);sun.position.set(-8,15,6);scene.add(sun);
  // Paved street with a tiled asphalt surface, gutters and only two crosswalks.
  box(scene,0,-.22,-43,16,.4,110,"#77777a");box(scene,-10,-.12,-43,4,.2,110,"#c3b9a9");box(scene,10,-.12,-43,4,.2,110,"#c3b9a9");
  const asphalt=new THREE.Mesh(new THREE.PlaneGeometry(16,110),new THREE.MeshStandardMaterial({map:asphaltTexture(),roughness:1}));asphalt.rotation.x=-Math.PI/2;asphalt.position.set(0,.005,-43);scene.add(asphalt);
  for(const x of[-8.05,8.05])box(scene,x,.02,-43,.18,.18,110,"#e4d5b9");
  for(const z of[-5,-57])for(let x=-6.2;x<=6.2;x+=2.05)box(scene,x,.035,z,1.35,.045,3.1,"#e5d9c5");
  // A side-street/plaza opening breaks the long corridor on the east side.
  box(scene,29,-.17,-43,42,.38,16,"#858184");
  const plaza=new THREE.Mesh(new THREE.PlaneGeometry(42,16),new THREE.MeshStandardMaterial({map:asphaltTexture(),roughness:1}));plaza.rotation.x=-Math.PI/2;plaza.position.set(29,.025,-43);scene.add(plaza);
  box(scene,29,-.08,-34.8,42,.18,.35,"#c3b9a9");box(scene,29,-.08,-51.2,42,.18,.35,"#c3b9a9");
  // Walk-in diner interior on the plaza. The west wall has a real doorway.
  const colliders=[];const solid=(minX,maxX,minZ,maxZ)=>colliders.push({minX,maxX,minZ,maxZ});
  const interactionSpots=[{id:"diner-till",x:27.7,z:-44.55,radius:2.15,title:"the diner",pointLabel:"the till",subtitle:"leave something for Pip to discover",tags:["fun","mischief"],dailyLimit:3}];let lastNearbyId=null;
  const diner=new THREE.Group();scene.add(diner);
  const dinerFloor=new THREE.Mesh(new THREE.PlaneGeometry(12,12),dither(mat("#b9d9d1")));dinerFloor.rotation.x=-Math.PI/2;dinerFloor.position.set(29,.045,-43);diner.add(dinerFloor);
  // Teal-and-cream checkerboard tiles.
  for(let ix=0;ix<8;ix++)for(let iz=0;iz<8;iz++){const tile=box(diner,23.75+ix*1.5,.055,-48.25+iz*1.5,1.46,.025,1.46,(ix+iz)%2?"#f7edda":"#79aaa4",dither(mat((ix+iz)%2?"#f7edda":"#79aaa4")));tile.position.y=.055}
  const wall=(x,y,z,w,h,d,color)=>{const m=box(diner,x,y,z,w,h,d,color,dither(mat(color)));ink(m);return m};
  // Back, side and front walls; doorway is deliberately left open on the west side.
  wall(29,1.8,-49,12,.36,.35,"#e6b9ad");wall(29,1.8,-37,12,.36,.35,"#e6b9ad");
  wall(35,1.8,-43,.35,3.6,12,"#a9cfc5");
  wall(23,1.8,-47.1,.35,3.6,3.8,"#a9cfc5");wall(23,1.8,-38.9,.35,3.6,3.8,"#a9cfc5");
  solid(22.75,23.25,-49.2,-45.0);solid(22.75,23.25,-41.0,-36.8);solid(34.8,35.2,-49.2,-36.8);solid(22.8,35.2,-49.25,-48.85);solid(22.8,35.2,-37.15,-36.75);
  // Diner counter, stools, booths, tables and arcade cabinets.
  const counter=box(diner,26.2,.85,-46.2,4.7,1.7,1.05,"#d58f82",dither(mat("#d58f82")));ink(counter);solid(23.75,28.65,-46.9,-45.5);
  const top=box(diner,26.2,1.75,-46.2,4.9,.16,1.2,"#f7edda",dither(mat("#f7edda")));ink(top);
  const register=box(diner,27.7,2.02,-46.15,.55,.42,.48,"#789da0",dither(mat("#789da0")));ink(register);solid(27.35,28.05,-46.45,-45.85);
  for(const [x,z] of [[30.4,-45.2],[32.7,-45.2],[30.4,-40.2]]){const table=box(diner,x,.9,z,1.5,.16,1.25,"#f2c47e",dither(mat("#f2c47e")));ink(table);solid(x-.82,x+.82,z-.72,z+.72);for(const sx of[-.55,.55])for(const sz of[-.42,.42])box(diner,x+sx,.43,z+sz,.12,.78,.12,"#514650");}
  for(const [x,z] of [[29.4,-45.2],[31.5,-45.2],[30.4,-42.8],[32.7,-42.8]]){const seat=box(diner,x,.55,z,.72,.95,.72,"#83aaa5",dither(mat("#83aaa5")));ink(seat);solid(x-.43,x+.43,z-.43,z+.43)}
  for(const [x,z] of [[33.7,-47.3],[33.7,-43.8]]){const cab=box(diner,x,1.35,z,.9,2.7,.8,"#8e83a9",dither(mat("#8e83a9")));ink(cab);box(diner,x,1.65,z-.42,.68,.88,.05,"#f2c47e",dither(mat("#f2c47e")));solid(x-.55,x+.55,z-.52,z+.52)}
  // Pastel menu board, pendant lights, window trim and little plants.
  const menu=box(diner,29,2.75,-48.65,3.2,1.05,.08,"#f7edda",dither(mat("#f7edda")));ink(menu);
  for(let i=0;i<4;i++)box(diner,28.1+i*.58,2.78,-48.58,.24,.48,.035,["#d58f82","#79aaa4","#f2c47e","#8e83a9"][i],dither(mat(["#d58f82","#79aaa4","#f2c47e","#8e83a9"][i])));
  const dinerLamps=[];for(const x of[26.2,31.8]){box(diner,x,3.15,-43,.07,.8,.07,"#514650");const lamp=box(diner,x,2.72,-43,.62,.24,.62,"#f2b05e",dither(mat("#f2b05e")));ink(lamp);dinerLamps.push(lamp)}
  const plant=box(diner,24.8,.55,-39.2,.55,.9,.55,"#78917c",dither(mat("#78917c")));ink(plant);solid(24.45,25.15,-39.55,-38.85);
  // Diner interior outlines and a warm pool of light.
  const dinerLight=new THREE.PointLight("#ffd39b",0,15,2);dinerLight.position.set(29,3.1,-43);scene.add(dinerLight);
  // shopfronts, street furniture and vegetation
  const colors=[["CORNER SHOP","#c58c70","#e8bd82","brick"],["CAFÉ","#b4b99a","#d58f70","siding"],["ART STUDIO","#a8b8b2","#e7bd78","brick"],["FLOWER SHOP","#d0a6a0","#91a77c","siding"]];
  let idx=0;for(let z=2;z>-90;z-=15){const a=colors[idx++%colors.length];const leftShop=shop(scene,-11.1+(idx%2)*.65,z,a[0],a[1],a[2],a[3],colliders);leftShop.scale.set(1+(idx%3)*.06,1+(idx%2)*.08,1);
   const b=colors[(idx+1)%colors.length];if(!(z<-30&&z>-60)){const rightShop=shop(scene,11.1-(idx%2)*.55,z-7,b[0],b[1],b[2],b[3],colliders);rightShop.scale.set(1+(idx%2)*.1,1+(idx%3)*.05,1)}
   vending(scene,-7.1+(idx%2)*.5,z-4,idx%2?"#d98262":"#8ba5a0");if(!(z<-30&&z>-60))vending(scene,7.1-(idx%2)*.6,z-10,"#d6a65f");
   for(const side of[-1,1]){const px=side*8.7,pz=z-5;box(scene,px,.55,pz,.72,1.1,.72,side<0?"#78917c":"#789da0");box(scene,px,.12,pz,.78,.2,.78,"#514650");box(scene,px,.99,pz,.78,.12,.78,"#514650");
    // street lamp
    box(scene,side*9.1,2.2,z-1,.12,4.4,.12,"#4c4149");box(scene,side*9.1,4.35,z-1,.8,.12,.12,"#4c4149");box(scene,side*8.75,4.25,z-1,.42,.22,.32,"#f2d6a2");
   }
   // bins
   for(let i=0;i<3;i++){box(scene,-5.6+i*.48,.48,z-1,.38,.95,.42,["#6f9b83","#7796b0","#d1b16e"][i]);box(scene,-5.6+i*.48,.98,z-1,.4,.1,.44,"#4c4149")}
   pole(scene,-13,z);pole(scene,13,z-7);
   wire(scene,[-13,6.8,z],[-.5,6.1,z-3],[13,6.8,z-7]);
  }
  // distant rooftops and soft tree silhouettes
  for(let i=0;i<12;i++){const x=(i%2?1:-1)*(19+(i%3)*4),z=-35-Math.floor(i/2)*12,h=7+(i%4)*2;box(scene,x,h/2,z,7,h,5,["#9caeb0","#b9aa9a","#a4b5a2"][i%3]);const crown=new THREE.Mesh(new THREE.IcosahedronGeometry(2.8,1),dither(mat("#829b87")));crown.position.set(x+(i%2?2:-2),h+2,z);scene.add(crown)}
  const pip=createPipDragon();pip.root.position.set(0,0,-8);scene.add(pip.root);const goal=new THREE.Vector3(0,0,-8);let pipPath=[],pipPathIndex=0;const pathGoal=new THREE.Vector3(Number.NaN,0,Number.NaN);
  const visitor=new THREE.Group();scene.add(visitor);const visitorBody=new THREE.Mesh(new THREE.CapsuleGeometry(.3,.72,4,8),mat("#d58f70"));visitorBody.position.y=.9;visitor.add(visitorBody);const visitorHead=new THREE.Mesh(new THREE.SphereGeometry(.23,10,8),mat("#f0c9a6"));visitorHead.position.y=1.52;visitor.add(visitorHead);visitor.visible=false;
  const bubble=document.createElement("div");bubble.className="pip-world-bubble";bubble.textContent="Pip is exploring";el.appendChild(bubble);
  let live=true;const load=()=>{if(!API)return;fetch(API+"/world",{credentials:"include"}).then(r=>r.ok?r.json():null).then(d=>{if(!live||!d)return;if(d.position)goal.set(THREE.MathUtils.clamp(d.position.x,-14,48),0,THREE.MathUtils.clamp(d.position.z,-95,6));bubble.textContent=d.live?.doing||d.live?.activity||"Pip is here"}).catch(()=>{})};load();const poll=setInterval(load,8000);
  const keys=new Set();let dragging=false,lastX=0,lastY=0,hasMoved=false,lastMapUpdate=0;
  const cameraSwitch=document.createElement("button");cameraSwitch.type="button";cameraSwitch.className="camera-switch";cameraSwitch.textContent="First person · V";cameraSwitch.setAttribute("aria-label","Switch to third-person view");el.appendChild(cameraSwitch);
  const toggleCamera=()=>{cameraMode=cameraMode==="first"?"third":"first";visitor.visible=cameraMode==="third";cameraSwitch.textContent=cameraMode==="first"?"First person · V":"Third person · V";cameraSwitch.setAttribute("aria-label",cameraMode==="first"?"Switch to third-person view":"Switch to first-person view")};
  const onCameraClick=e=>{e.stopPropagation();toggleCamera()};cameraSwitch.addEventListener("click",onCameraClick);
  const forwardVec=new THREE.Vector3(),rightVec=new THREE.Vector3(),moveVec=new THREE.Vector3();
  const landmarks=[{id:"corner-shop",label:"Corner Shop",x:-11.1,z:2},{id:"cafe",label:"Café",x:11.1,z:-20},{id:"art-studio",label:"Art Studio",x:-11.1,z:-28},{id:"flower-shop",label:"Flower Shop",x:11.1,z:-65}];
  const down=e=>{if(e.button!==0)return;dragging=true;lastX=e.clientX;lastY=e.clientY;renderer.domElement.setPointerCapture(e.pointerId)};
  const move=e=>{if(!dragging)return;yaw-=(e.clientX-lastX)*.003;pitch=THREE.MathUtils.clamp(pitch-(e.clientY-lastY)*.003,-1.4835,1.4835);lastX=e.clientX;lastY=e.clientY};
  const up=()=>dragging=false;const kd=e=>{const k=e.key.toLowerCase();if(k==="v"){toggleCamera();return}if(["input","textarea","select"].includes(e.target?.tagName?.toLowerCase())||e.target?.isContentEditable)return;keys.add(k);if(["arrowup","arrowdown","arrowleft","arrowright"," "].includes(k))e.preventDefault();if(["w","a","s","d","arrowup","arrowdown","arrowleft","arrowright"].includes(k)&&!hasMoved){hasMoved=true;el.classList.add("has-moved")}};const ku=e=>keys.delete(e.key.toLowerCase());
  renderer.domElement.addEventListener("pointerdown",down);renderer.domElement.addEventListener("pointermove",move);renderer.domElement.addEventListener("pointerup",up);renderer.domElement.addEventListener("pointercancel",up);window.addEventListener("keydown",kd);window.addEventListener("keyup",ku);
  let frame;const clock=new THREE.Clock();const draw=()=>{frame=requestAnimationFrame(draw);const dt=Math.min(clock.getDelta(),.05);const dinerDistance=Math.hypot(visitorPosition.x-27.7,visitorPosition.z+44.55);dinerLight.intensity=THREE.MathUtils.damp(dinerLight.intensity,dinerDistance<5?1.8:0,4,dt);for(let i=0;i<dinerLamps.length;i++)dinerLamps[i].rotation.z=Math.sin(clock.elapsedTime*1.25+i*.8)*.025;
   const f=(keys.has("w")||keys.has("arrowup")?1:0)-(keys.has("s")||keys.has("arrowdown")?1:0);const side=(keys.has("d")||keys.has("arrowright")?1:0)-(keys.has("a")||keys.has("arrowleft")?1:0);
   forwardVec.set(Math.sin(yaw),0,-Math.cos(yaw));rightVec.set(Math.cos(yaw),0,Math.sin(yaw));moveVec.set(0,0,0).addScaledVector(forwardVec,f).addScaledVector(rightVec,side);
   if(moveVec.lengthSq()>0){moveVec.normalize().multiplyScalar(5*dt);visitorPosition.z=THREE.MathUtils.clamp(visitorPosition.z+moveVec.z,-98,8);const plazaAccess=visitorPosition.z<-35&&visitorPosition.z>-51;visitorPosition.x=THREE.MathUtils.clamp(visitorPosition.x+moveVec.x,-15,plazaAccess?49:15)}
   const playerRadius=.42;for(let pass=0;pass<3;pass++)for(const b of colliders){const qx=THREE.MathUtils.clamp(visitorPosition.x,b.minX,b.maxX),qz=THREE.MathUtils.clamp(visitorPosition.z,b.minZ,b.maxZ),dx=visitorPosition.x-qx,dz=visitorPosition.z-qz,d2=dx*dx+dz*dz;if(d2<playerRadius*playerRadius){if(d2>.000001){const d=Math.sqrt(d2),push=(playerRadius-d)/d;visitorPosition.x+=dx*push;visitorPosition.z+=dz*push}else{const faces=[{d:visitorPosition.x-b.minX,x:-1,z:0},{d:b.maxX-visitorPosition.x,x:1,z:0},{d:visitorPosition.z-b.minZ,x:0,z:-1},{d:b.maxZ-visitorPosition.z,x:0,z:1}].sort((a,b)=>a.d-b.d);const face=faces[0],push=face.d+playerRadius;visitorPosition.x+=face.x*push;visitorPosition.z+=face.z*push}}}
   if(!Number.isFinite(pathGoal.x)||pathGoal.distanceTo(goal)>.75){pipPath=findPath(pip.root.position,goal,colliders);pipPathIndex=0;pathGoal.copy(goal)}
   let waypoint=pipPath[pipPathIndex]||null;let dx=waypoint?waypoint.x-pip.root.position.x:0,dz=waypoint?waypoint.z-pip.root.position.z:0,gap=Math.hypot(dx,dz);if(waypoint&&gap<.28){pipPathIndex++;waypoint=pipPath[pipPathIndex]||null;dx=waypoint?waypoint.x-pip.root.position.x:0;dz=waypoint?waypoint.z-pip.root.position.z:0;gap=Math.hypot(dx,dz)}const moving=!!waypoint&&gap>.08;if(moving){const step=Math.min(gap,dt*1.15);pip.root.position.x+=dx/gap*step;pip.root.position.z+=dz/gap*step;pip.root.rotation.y=Math.atan2(dx,dz)+Math.PI}pip.update(clock.elapsedTime,moving);
   visitor.position.set(visitorPosition.x,0,visitorPosition.z);visitor.rotation.y=yaw;
   if(cameraMode==="first"){camera.position.copy(visitorPosition);camera.rotation.order="YXZ";camera.rotation.set(pitch,yaw,0)}else{camera.position.set(visitorPosition.x+Math.sin(yaw)*5,2.8+pitch*1.5,visitorPosition.z+Math.cos(yaw)*5);camera.lookAt(visitorPosition.x,1.25+pitch*.35,visitorPosition.z)}
   if(clock.elapsedTime-lastMapUpdate>.1){lastMapUpdate=clock.elapsedTime;window.dispatchEvent(new CustomEvent("pip-world-position",{detail:{player:{x:visitorPosition.x,z:visitorPosition.z,yaw},pip:{x:pip.root.position.x,z:pip.root.position.z},landmarks}}))}
   const bagNearby=Math.hypot(visitorPosition.x-pip.root.position.x,visitorPosition.z-pip.root.position.z)<=2.35?{id:"pip-bag",x:pip.root.position.x,z:pip.root.position.z,radius:2.35,title:"Pip's bag",pointLabel:"Pip",subtitle:"A little look at what Pip is carrying",tags:["his things"],dailyLimit:0}:null;const nearby=bagNearby||interactionSpots.find(spot=>Math.hypot(visitorPosition.x-spot.x,visitorPosition.z-spot.z)<=spot.radius)||null;if((nearby?.id||null)!==lastNearbyId){lastNearbyId=nearby?.id||null;window.dispatchEvent(new CustomEvent("pip-nearby-interaction",{detail:nearby}))}
   const p=pip.root.position.clone();p.y+=2.8;p.project(camera);bubble.style.left=((p.x+1)/2*el.clientWidth)+"px";bubble.style.top=((1-p.y)/2*el.clientHeight)+"px";bubble.style.display=p.z<1?"block":"none";renderer.render(scene,camera)};
  const resize=()=>{const w=el.clientWidth,h=el.clientHeight;camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h,false)};const ro=new ResizeObserver(resize);ro.observe(el);resize();draw();
  return()=>{live=false;clearInterval(poll);cancelAnimationFrame(frame);ro.disconnect();renderer.domElement.removeEventListener("pointerdown",down);renderer.domElement.removeEventListener("pointermove",move);renderer.domElement.removeEventListener("pointerup",up);renderer.domElement.removeEventListener("pointercancel",up);window.removeEventListener("keydown",kd);window.removeEventListener("keyup",ku);cameraSwitch.removeEventListener("click",onCameraClick);cameraSwitch.remove();bubble.remove();renderer.dispose();el.removeChild(renderer.domElement)}
 },[]);
 return <div className="world-full" ref={host}><div className="world-help">WASD / ARROWS TO WALK · DRAG TO LOOK</div></div>
}
