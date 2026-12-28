import React,{useEffect,useRef} from "react";
import * as THREE from "three";
import {createPipDragon} from "./PipDragon.js";
const API=import.meta.env.VITE_PIP_API||"";
function mat(color,roughness=1){return new THREE.MeshStandardMaterial({color,roughness,flatShading:true})}
function box(g,x,y,z,w,h,d,color){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat(color));m.position.set(x,y,z);g.add(m);return m}
function shop(scene,x,z,name,color){
 const g=new THREE.Group();scene.add(g);
 box(g,x,2.1,z,5.8,4.2,2.1,"#e7cba4");
 box(g,x,1.65,z-1.12,5.5,1.25,.12,"#493c46");
 box(g,x,3.35,z-1.12,5.5,.22,.12,color);
 for(const dx of[-1.65,1.65]){box(g,x+dx,2.15,z-1.2,1.25,1.25,.1,"#9eb9b1");box(g,x+dx,2.15,z-1.27,1.32,.08,.08,"#493c46")}
 box(g,x,2.05,z-1.24,.9,1.5,.12,"#bd8e64");
 box(g,x,4.15,z-1.15,3.4,.52,.18,color);
 const canvas=document.createElement("canvas");canvas.width=512;canvas.height=96;const c=canvas.getContext("2d");c.fillStyle="#fbf2e1";c.fillRect(0,0,512,96);c.fillStyle="#2a2338";c.font="bold 52px Georgia";c.textAlign="center";c.fillText(name,256,65);const tex=new THREE.CanvasTexture(canvas);const sign=new THREE.Mesh(new THREE.PlaneGeometry(3.25,.6),new THREE.MeshBasicMaterial({map:tex,transparent:true}));sign.position.set(x,4.15,z-1.26);g.add(sign);
 for(const dx of[-2.35,2.35])box(g,x+dx,1.1,z-1.5,.25,2.2,.25,"#66515a");
}
function vending(scene,x,z,color){box(scene,x,1.1,z,.95,2.2,.75,"#4a5960");box(scene,x,1.15,z-.39,.68,1.25,.05,color);for(let i=0;i<3;i++)box(scene,x-.2+i*.2,.5,z-.44,.12,.12,.04,"#f2b05e")}
export default function World({world}){
 const host=useRef(null);
 useEffect(()=>{
  const el=host.current,scene=new THREE.Scene();scene.background=new THREE.Color("#b8b2a3");scene.fog=new THREE.Fog("#b8b2a3",24,75);
  const camera=new THREE.PerspectiveCamera(72,1,.1,140);camera.position.set(0,1.62,9);let yaw=0,pitch=0;
  const renderer=new THREE.WebGLRenderer({antialias:false,alpha:false});renderer.setPixelRatio(1);renderer.outputColorSpace=THREE.SRGBColorSpace;el.appendChild(renderer.domElement);
  scene.add(new THREE.HemisphereLight("#f6e7cf","#706477",2));const sun=new THREE.DirectionalLight("#ffe4b7",2.2);sun.position.set(-8,15,6);scene.add(sun);
  box(scene,0,-.22,-24,24,.4,90,"#b6a78f");box(scene,-12,.2,-24,.5,.5,90,"#8b837c");box(scene,12,.2,-24,.5,.5,90,"#8b837c");
  for(let z=4;z>-65;z-=7){box(scene,0,-.015,z,1.1,.03,2.5,"#e6d2a8")}
  for(let z=0;z>-60;z-=12){shop(scene,-8,z,"CORNER SHOP",z%2?"#c98e69":"#a4a982");shop(scene,8,z-4,"CAFÉ", "#d7a65f");vending(scene,-4.7,z-3,"#d98262");vending(scene,4.7,z-8,"#8ba5a0");box(scene,-10.7,.7,z-2,.5,1.4,.5,"#6d806f");box(scene,10.7,.7,z-6,.5,1.4,.5,"#6d806f")}
  for(let z=0;z>-60;z-=8){const pole1=box(scene,-11,5,z,.12,10,.12,"#4c4149");const pole2=box(scene,11,5,z-4,.12,10,.12,"#4c4149");}
  const wireMat=new THREE.LineBasicMaterial({color:"#544b55"});for(let z=0;z>-55;z-=12){const points=[new THREE.Vector3(-11,8,z),new THREE.Vector3(0,7.2,z-2),new THREE.Vector3(11,8,z-4)];scene.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(points),wireMat))}
  const pip=createPipDragon();pip.root.position.set(0,0,-8);scene.add(pip.root);const goal=new THREE.Vector3(0,0,-8);
  const bubble=document.createElement("div");bubble.className="pip-world-bubble";bubble.textContent="Pip is exploring";el.appendChild(bubble);
  let live=true;const load=()=>{if(!API)return;fetch(API+"/world",{credentials:"include"}).then(r=>r.ok?r.json():null).then(d=>{if(!live||!d)return;if(d.position)goal.set(d.position.x,0,-Math.max(4,Math.abs(d.position.z)));bubble.textContent=d.live?.doing||d.live?.activity||"Pip is here"}).catch(()=>{})};load();const poll=setInterval(load,8000);
  const keys=new Set();let dragging=false,lastX=0,lastY=0;
  const down=e=>{if(e.button!==0)return;dragging=true;lastX=e.clientX;lastY=e.clientY;renderer.domElement.setPointerCapture(e.pointerId)};
  const move=e=>{if(!dragging)return;yaw-=(e.clientX-lastX)*.004;pitch=THREE.MathUtils.clamp(pitch-(e.clientY-lastY)*.003,-.65,.65);lastX=e.clientX;lastY=e.clientY};
  const up=()=>dragging=false;const kd=e=>{keys.add(e.key.toLowerCase());if(["arrowup","arrowdown","arrowleft","arrowright"," "].includes(e.key.toLowerCase()))e.preventDefault()};const ku=e=>keys.delete(e.key.toLowerCase());
  renderer.domElement.addEventListener("pointerdown",down);renderer.domElement.addEventListener("pointermove",move);renderer.domElement.addEventListener("pointerup",up);renderer.domElement.addEventListener("pointercancel",up);window.addEventListener("keydown",kd);window.addEventListener("keyup",ku);
  let frame;const clock=new THREE.Clock();const draw=()=>{frame=requestAnimationFrame(draw);const dt=Math.min(clock.getDelta(),.05);const forward=(keys.has("w")||keys.has("arrowup")?1:0)-(keys.has("s")||keys.has("arrowdown")?1:0);const side=(keys.has("d")||keys.has("arrowright")?1:0)-(keys.has("a")||keys.has("arrowleft")?1:0);camera.position.x=THREE.MathUtils.clamp(camera.position.x+(side*Math.cos(yaw)-forward*Math.sin(yaw))*dt*5,-9.5,9.5);camera.position.z=THREE.MathUtils.clamp(camera.position.z+(-forward*Math.cos(yaw)-side*Math.sin(yaw))*dt*5,-58,8);camera.rotation.order="YXZ";camera.rotation.y=yaw;camera.rotation.x=pitch;
   const dx=goal.x-pip.root.position.x,dz=goal.z-pip.root.position.z,gap=Math.hypot(dx,dz),moving=gap>.15;if(moving){const step=Math.min(gap,dt*1.2);pip.root.position.x+=dx/gap*step;pip.root.position.z+=dz/gap*step;pip.root.rotation.y=Math.atan2(dx,dz)+Math.PI}pip.update(clock.elapsedTime,moving);
   const p=pip.root.position.clone();p.y+=2.8;p.project(camera);bubble.style.left=((p.x+1)/2*el.clientWidth)+"px";bubble.style.top=((1-p.y)/2*el.clientHeight)+"px";bubble.style.display=p.z<1?"block":"none";renderer.render(scene,camera)};
  const resize=()=>{const w=el.clientWidth,h=el.clientHeight;camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h,false)};const ro=new ResizeObserver(resize);ro.observe(el);resize();draw();
  return()=>{live=false;clearInterval(poll);cancelAnimationFrame(frame);ro.disconnect();renderer.domElement.removeEventListener("pointerdown",down);renderer.domElement.removeEventListener("pointermove",move);renderer.domElement.removeEventListener("pointerup",up);renderer.domElement.removeEventListener("pointercancel",up);window.removeEventListener("keydown",kd);window.removeEventListener("keyup",ku);bubble.remove();renderer.dispose();el.removeChild(renderer.domElement)}
 },[]);
 return <div className="world-full" ref={host}><div className="world-help">WASD / ARROWS TO WALK · DRAG TO LOOK</div></div>
}
