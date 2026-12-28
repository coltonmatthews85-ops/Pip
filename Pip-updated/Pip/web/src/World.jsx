import React,{useEffect,useRef,useState} from "react";
import * as THREE from "three";
import {OutlineEffect} from "three/examples/jsm/effects/OutlineEffect.js";
import {addGrass,blob,toon} from "./look.js";
import {createPipDragon} from "./PipDragon.js";

const API=import.meta.env.VITE_PIP_API||"http://localhost:8000";
const touchKeys=new Set();

function makeMaterial(color,roughness=1){return toon(color)}
function addTree(scene,x,z){const trunk=new THREE.Mesh(new THREE.CylinderGeometry(.16,.22,1.4,5),makeMaterial("#80674d"));trunk.position.set(x,.7,z);scene.add(trunk);const crown=new THREE.Mesh(new THREE.IcosahedronGeometry(1.15,0),makeMaterial("#6f8d62"));crown.position.set(x,1.9,z);scene.add(crown)}
function addObject(scene,obj){
 const {kind,x,z}=obj;
 if(kind==="tree"){addTree(scene,x,z);return}
 if(kind==="pond"){const p=new THREE.Mesh(new THREE.CircleGeometry(2.4,10),new THREE.MeshStandardMaterial({color:"#86b9b3",roughness:.3}));p.rotation.x=-Math.PI/2;p.position.set(x,.015,z);scene.add(p);return}
 if(kind==="cottage"){const body=new THREE.Mesh(new THREE.BoxGeometry(3,2,2.5),makeMaterial("#d8bd91"));body.position.set(x,1,z);scene.add(body);const roof=new THREE.Mesh(new THREE.ConeGeometry(2.4,1.8,4),makeMaterial("#906b5d"));roof.position.set(x,2.9,z);roof.rotation.y=Math.PI/4;scene.add(roof);return}
 const rock=new THREE.Mesh(new THREE.DodecahedronGeometry(.65,0),makeMaterial("#aaa38d"));rock.position.set(x,.45,z);scene.add(rock);
}

const PROPS={food:[[1,.9,1],"#a8485f"],bed:[[1.8,.35,1.2],"#7fa36f"],telescope:[[.25,1.5,.25],"#8d8f99"],radio:[[.8,.5,.4],"#70523c"]};
function addPiece(group,p){
 const geo=p.shape==="cylinder"?new THREE.CylinderGeometry(p.w/2,p.w/2,p.h,10):p.shape==="cone"?new THREE.ConeGeometry(p.w/2,p.h,8):p.shape==="sphere"?new THREE.IcosahedronGeometry(p.w/2,1):new THREE.BoxGeometry(p.w,p.h,p.d);
 const mat=makeMaterial(p.color),m=new THREE.Mesh(geo,mat);m.position.set(p.x,p.y+p.h/2,p.z);m.rotation.y=p.turn*Math.PI/180;
 if(p.svg){const img=new Image(),c=document.createElement("canvas");c.width=c.height=256;const tex=new THREE.CanvasTexture(c);mat.map=tex;
  img.onload=()=>{c.getContext("2d").drawImage(img,0,0,256,256);tex.needsUpdate=true};
  img.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(p.svg.includes("xmlns=")?p.svg:p.svg.replace("<svg",'<svg xmlns="http://www.w3.org/2000/svg"'))}
 if(p.anim)m.userData={...p,baseY:m.position.y,baseR:{x:m.rotation.x,y:m.rotation.y,z:m.rotation.z}};
 group.add(m);if(p.y<=.05&&p.h>.2)blob(group,p.x,p.z,Math.min(Math.max(p.w,p.d)*.75,Math.min(p.w,p.d)*1.2))}
function animatePieces(group,t){for(const m of group.children){const u=m.userData;if(!u.anim)continue;const s=t*u.speed;
 if(u.anim==="spin")m.rotation[u.axis]=u.baseR[u.axis]+s;else if(u.anim==="sway")m.rotation.z=u.baseR.z+Math.sin(s*2)*.15;
 else if(u.anim==="bob")m.position.y=u.baseY+Math.sin(s*2)*.25;else{m.material.emissive.set(u.color);m.material.emissiveIntensity=.4+.4*Math.sin(s*3)}}}

function addTape(group,pieces){const xs=pieces.map(p=>p.x),zs=pieces.map(p=>p.z),x0=Math.min(...xs)-1.5,x1=Math.max(...xs)+1.5,z0=Math.min(...zs)-1.5,z1=Math.max(...zs)+1.5;
 const strip=(x,z,w,d)=>addPiece(group,{x,y:.7,z,w,h:.18,d,color:"#f2c230",turn:0});strip((x0+x1)/2,z0,x1-x0,.06);strip((x0+x1)/2,z1,x1-x0,.06);strip(x0,(z0+z1)/2,.06,z1-z0);strip(x1,(z0+z1)/2,.06,z1-z0);
 for(const x of[x0,x1])for(const z of[z0,z1])addPiece(group,{x,y:0,z,w:.15,h:1,d:.15,color:"#d9622b",turn:0})}

export default function World(){
 const ref=useRef(null),[worldName,setWorldName]=useState("PIP'S MEADOW"),[worldStatus,setWorldStatus]=useState("Saved world");
 useEffect(()=>{
  const el=ref.current,scene=new THREE.Scene();
  scene.background=new THREE.Color("#bfe6ff");scene.fog=new THREE.FogExp2("#bfe6ff",.017);
  const camera=new THREE.PerspectiveCamera(35,el.clientWidth/el.clientHeight,.1,120);
  const renderer=new THREE.WebGLRenderer({antialias:true});renderer.setSize(el.clientWidth,el.clientHeight);renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));el.appendChild(renderer.domElement);
  const ink=new OutlineEffect(renderer,{defaultThickness:.004,defaultColor:[.23,.15,.12]}),sway=addGrass(scene);
  scene.add(new THREE.HemisphereLight("#8ecae6","#588157",2.2));
  const sun=new THREE.DirectionalLight("#fff1d6",2.4);sun.position.set(-7,14,9);scene.add(sun);
  const ground=new THREE.Mesh(new THREE.PlaneGeometry(70,70),makeMaterial("#8fd16a"));ground.rotation.x=-Math.PI/2;ground.position.y=-.08;scene.add(ground);

  for(let i=0;i<24;i++){const pebble=new THREE.Mesh(new THREE.DodecahedronGeometry(.12,0),makeMaterial("#d5cbb1"));pebble.position.set(Math.sin(i*4.1)*13,.03,Math.cos(i*2.7)*13);scene.add(pebble)}
  const dragon=createPipDragon(),pip=dragon.root;scene.add(pip);pip.rotation.order="YXZ";
  const shadow=blob(scene,0,2,.8);
  const visitor=new THREE.Mesh(new THREE.ConeGeometry(.45,1.5,6),makeMaterial("#6d7fa6"));visitor.position.set(3,.7,6);scene.add(visitor);
  const goal=new THREE.Vector3(0,0,2);
  const bubble=document.createElement("div");el.style.position="relative";bubble.style.cssText="position:absolute;display:none;transform:translate(-50%,-100%);max-width:220px;padding:6px 10px;border-radius:12px;background:#fffdf6;color:#273329;font-size:13px;pointer-events:none;box-shadow:0 2px 8px #0003";el.appendChild(bubble);
  const think=live=>{const text=[live?.doing,live?.thought].filter(Boolean).join(" · ");if(!text)return;bubble.textContent=text;bubble.style.display="block"};
  const built=new THREE.Group();scene.add(built);let shown="",seen="";
  const showBuilds=list=>{const key=(list||[]).map(b=>b.id+":"+b.done).join();if(key===shown)return;shown=key;built.clear();(list||[]).forEach(b=>{b.pieces.forEach(p=>addPiece(built,p));if(!b.done)addTape(built,b.pieces)})};
  const showObjects=list=>{const key=(list||[]).map(o=>o.id).join();if(key===seen)return;seen=key;objectsGroup.clear();(list||[]).forEach(o=>{const q=PROPS[o.kind];q?addPiece(objectsGroup,{x:o.x,y:0,z:o.z,w:q[0][0],h:q[0][1],d:q[0][2],color:q[1],turn:0}):addObject(objectsGroup,o)})};
  const objectsGroup=new THREE.Group();scene.add(objectsGroup);
  let alive=true;
  const follow=()=>fetch(API+"/world",{credentials:"include"}).then(r=>r.ok?r.json():Promise.reject()).then(d=>{if(!alive)return;if(d.position)goal.set(d.position.x,0,d.position.z);showBuilds(d.builds);think(d.live);showObjects(d.objects)}).catch(()=>{});
  const poll=setInterval(follow,2000);
  fetch(API+"/world",{credentials:"include"}).then(r=>r.ok?r.json():Promise.reject()).then(data=>{if(!alive)return;setWorldName((data.name||"Pip's Meadow").toUpperCase());showObjects(data.objects);if(data.position){pip.position.x=data.position.x;pip.position.z=data.position.z;goal.set(data.position.x,0,data.position.z)}showBuilds(data.builds);think(data.live);setWorldStatus("World loaded")}).catch(()=>{if(!alive)return;setWorldStatus("Local preview")});
  const keys=new Set();let yaw=0,zoom=8,drag=false,lastX=0,lastY=0;
  const down=e=>{keys.add(e.key.toLowerCase());if(["arrowup","arrowdown","arrowleft","arrowright"," "].includes(e.key.toLowerCase()))e.preventDefault()};
  const up=e=>keys.delete(e.key.toLowerCase());
  window.addEventListener("keydown",down);window.addEventListener("keyup",up);
  const pointerDown=e=>{if(e.target.closest(".world-pad"))return;drag=true;lastX=e.clientX;lastY=e.clientY;renderer.domElement.setPointerCapture?.(e.pointerId)};
  const pointerMove=e=>{if(!drag)return;yaw-=(e.clientX-lastX)*.006;zoom=THREE.MathUtils.clamp(zoom+(e.clientY-lastY)*.035,5,15);lastX=e.clientX;lastY=e.clientY};
  const pointerUp=()=>{drag=false};
  const wheel=e=>{zoom=THREE.MathUtils.clamp(zoom+(e.deltaY>0?1:-1),5,15)};
  renderer.domElement.addEventListener("pointerdown",pointerDown);renderer.domElement.addEventListener("pointermove",pointerMove);renderer.domElement.addEventListener("pointerup",pointerUp);renderer.domElement.addEventListener("pointercancel",pointerUp);renderer.domElement.addEventListener("wheel",wheel,{passive:true});
  
  const frameClock=new THREE.Clock();let frame;
  const draw=()=>{
   frame=requestAnimationFrame(draw);const dt=Math.min(frameClock.getDelta(),.05);
   let forward=(keys.has("w")||keys.has("arrowup")||touchKeys.has("up")?1:0)-(keys.has("s")||keys.has("arrowdown")||touchKeys.has("down")?1:0);
   let side=(keys.has("d")||keys.has("arrowright")||touchKeys.has("right")?1:0)-(keys.has("a")||keys.has("arrowleft")||touchKeys.has("left")?1:0);
   if(forward||side){const len=Math.hypot(forward,side);const step=4.2*dt/len;visitor.position.x=THREE.MathUtils.clamp(visitor.position.x+(side*Math.cos(yaw)+forward*-Math.sin(yaw))*step,-24,24);visitor.position.z=THREE.MathUtils.clamp(visitor.position.z+(-side*Math.sin(yaw)-forward*Math.cos(yaw))*step,-24,24)}
   const dx=goal.x-pip.position.x,dz=goal.z-pip.position.z,gap=Math.hypot(dx,dz),moving=gap>.05;
   if(moving){const step=Math.min(gap,.9*dt*(gap>2?2:1));pip.position.x+=dx/gap*step;pip.position.z+=dz/gap*step;pip.rotation.y=Math.atan2(dx,dz)+Math.PI}
   const hop=Math.abs(Math.sin(performance.now()*.008)),breath=Math.sin(performance.now()*.002);
   pip.position.y=moving?hop*.3:0;const tall=moving?.9+hop*.2:1+breath*.02;pip.scale.set(1/Math.sqrt(tall),tall,1/Math.sqrt(tall));pip.rotation.x=moving?-.08:0;
   shadow.position.set(pip.position.x,-.06,pip.position.z);sway(performance.now()/1000);
   dragon.update(performance.now()/1000,moving);animatePieces(built,performance.now()/1000);
   const target=new THREE.Vector3(visitor.position.x+Math.sin(yaw)*zoom*1.1,1+zoom*.77,visitor.position.z+Math.cos(yaw)*zoom*1.1);
   camera.position.lerp(target,.12);camera.lookAt(visitor.position.x,1,visitor.position.z);
   ink.render(scene,camera);
   const head=pip.position.clone();head.y+=2.6;head.project(camera);bubble.style.left=(head.x+1)/2*el.clientWidth+"px";bubble.style.top=(1-head.y)/2*el.clientHeight+"px";bubble.style.visibility=head.z<1?"visible":"hidden";
  };draw();
  const resize=()=>{camera.aspect=el.clientWidth/el.clientHeight;camera.updateProjectionMatrix();renderer.setSize(el.clientWidth,el.clientHeight)};
  window.addEventListener("resize",resize);
  return()=>{alive=false;clearInterval(poll);bubble.remove();cancelAnimationFrame(frame);window.removeEventListener("resize",resize);window.removeEventListener("keydown",down);window.removeEventListener("keyup",up);renderer.domElement.removeEventListener("pointerdown",pointerDown);renderer.domElement.removeEventListener("pointermove",pointerMove);renderer.domElement.removeEventListener("pointerup",pointerUp);renderer.domElement.removeEventListener("pointercancel",pointerUp);renderer.domElement.removeEventListener("wheel",wheel);renderer.dispose();if(el.contains(renderer.domElement))el.removeChild(renderer.domElement)};
 },[]);
 const hold=(direction,on)=>e=>{e.preventDefault();const event=new CustomEvent("pip-control",{detail:{direction,on}});window.dispatchEvent(event)};
 useEffect(()=>{const handler=e=>{if(e.detail.on)touchKeys.add(e.detail.direction);else touchKeys.delete(e.detail.direction)};window.addEventListener("pip-control",handler);return()=>window.removeEventListener("pip-control",handler)},[]);

 return <div className="world"><div className="world-label">🌿 {worldName} <span>WASD / arrows to move · drag to look · scroll to zoom</span></div><div className="canvas" ref={ref}/><div className="world-note"><b>Pip is here</b><small>{worldStatus} · Explore his meadow.</small></div><div className="world-pad" aria-label="Touch movement controls"><button onPointerDown={hold("up",true)} onPointerUp={hold("up",false)} onPointerLeave={hold("up",false)}>↑</button><div><button onPointerDown={hold("left",true)} onPointerUp={hold("left",false)} onPointerLeave={hold("left",false)}>←</button><button onPointerDown={hold("down",true)} onPointerUp={hold("down",false)} onPointerLeave={hold("down",false)}>↓</button><button onPointerDown={hold("right",true)} onPointerUp={hold("right",false)} onPointerLeave={hold("right",false)}>→</button></div></div></div>;
}
