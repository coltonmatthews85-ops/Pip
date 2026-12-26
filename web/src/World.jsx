import React,{useEffect,useRef,useState} from "react";
import * as THREE from "three";

const API=import.meta.env.VITE_PIP_API||"http://localhost:8000";
const touchKeys=new Set();

function makeMaterial(color,roughness=1){return new THREE.MeshStandardMaterial({color,roughness,flatShading:true})}
function addTree(scene,x,z){const trunk=new THREE.Mesh(new THREE.CylinderGeometry(.16,.22,1.4,5),makeMaterial("#80674d"));trunk.position.set(x,.7,z);scene.add(trunk);const crown=new THREE.Mesh(new THREE.IcosahedronGeometry(1.15,0),makeMaterial("#6f8d62"));crown.position.set(x,1.9,z);scene.add(crown)}
function addObject(scene,obj){
 const {kind,x,z}=obj;
 if(kind==="tree"){addTree(scene,x,z);return}
 if(kind==="pond"){const p=new THREE.Mesh(new THREE.CircleGeometry(2.4,10),new THREE.MeshStandardMaterial({color:"#86b9b3",roughness:.3}));p.rotation.x=-Math.PI/2;p.position.set(x,.015,z);scene.add(p);return}
 if(kind==="cottage"){const body=new THREE.Mesh(new THREE.BoxGeometry(3,2,2.5),makeMaterial("#d8bd91"));body.position.set(x,1,z);scene.add(body);const roof=new THREE.Mesh(new THREE.ConeGeometry(2.4,1.8,4),makeMaterial("#906b5d"));roof.position.set(x,2.9,z);roof.rotation.y=Math.PI/4;scene.add(roof);return}
 const rock=new THREE.Mesh(new THREE.DodecahedronGeometry(.65,0),makeMaterial("#aaa38d"));rock.position.set(x,.45,z);scene.add(rock);
}

export default function World(){
 const ref=useRef(null),[worldName,setWorldName]=useState("PIP'S MEADOW"),[worldStatus,setWorldStatus]=useState("Saved world");
 useEffect(()=>{
  const el=ref.current,scene=new THREE.Scene();
  scene.background=new THREE.Color("#dce7d4");scene.fog=new THREE.Fog("#dce7d4",28,75);
  const camera=new THREE.PerspectiveCamera(52,el.clientWidth/el.clientHeight,.1,120);
  const renderer=new THREE.WebGLRenderer({antialias:true});renderer.setSize(el.clientWidth,el.clientHeight);renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));el.appendChild(renderer.domElement);
  scene.add(new THREE.HemisphereLight(0xffffff,0x87977a,2));
  const sun=new THREE.DirectionalLight(0xffffff,2);sun.position.set(-7,14,9);scene.add(sun);
  const ground=new THREE.Mesh(new THREE.PlaneGeometry(70,70),makeMaterial("#9eb78d"));ground.rotation.x=-Math.PI/2;ground.position.y=-.08;scene.add(ground);
  const path=new THREE.Mesh(new THREE.PlaneGeometry(3,48),makeMaterial("#c9b99a"));path.rotation.x=-Math.PI/2;path.position.set(0,-.045,-4);scene.add(path);
  for(let i=0;i<24;i++){const pebble=new THREE.Mesh(new THREE.DodecahedronGeometry(.12,0),makeMaterial("#d5cbb1"));pebble.position.set(Math.sin(i*4.1)*13,.03,Math.cos(i*2.7)*13);scene.add(pebble)}
  const pip=new THREE.Group();scene.add(pip);
  const body=new THREE.Mesh(new THREE.IcosahedronGeometry(.7,1),makeMaterial("#819e79"));body.scale.set(1.25,.85,1);body.position.y=.9;pip.add(body);
  const head=new THREE.Mesh(new THREE.IcosahedronGeometry(.46,1),makeMaterial("#91ad86"));head.position.set(0,1.65,-.42);pip.add(head);
  for(const x of[-.18,.18]){const eye=new THREE.Mesh(new THREE.SphereGeometry(.05,8,6),makeMaterial("#273329"));eye.position.set(x,1.7,-.83);pip.add(eye)}
  for(const x of[-.27,.27]){const horn=new THREE.Mesh(new THREE.ConeGeometry(.12,.38,5),makeMaterial("#d7c69f"));horn.position.set(x,2.08,-.35);pip.add(horn)}
  for(const x of[-.7,.7]){const wing=new THREE.Mesh(new THREE.ConeGeometry(.55,.8,4),makeMaterial("#b3a88c"));wing.position.set(x,1.1,.1);wing.rotation.z=x<0?-.9:.9;pip.add(wing)}
  const objectsGroup=new THREE.Group();scene.add(objectsGroup);
  let alive=true,lastSavedX=0,lastSavedZ=2,saveClock=0,wasMoving=false;
  fetch(API+"/world",{credentials:"include"}).then(r=>r.ok?r.json():Promise.reject()).then(data=>{if(!alive)return;setWorldName((data.name||"Pip's Meadow").toUpperCase());objectsGroup.clear();(data.objects||[]).forEach(o=>addObject(objectsGroup,o));if(data.position){pip.position.x=data.position.x;pip.position.z=data.position.z;lastSavedX=pip.position.x;lastSavedZ=pip.position.z}setWorldStatus("World loaded")}).catch(()=>{if(!alive)return;[[-4,-4,"cottage"],[-8,1,"tree"],[6,-2,"pond"],[8,-7,"tree"],[10,2,"tree"]].forEach(([x,z,kind])=>addObject(objectsGroup,{x,z,kind}));setWorldStatus("Local preview")});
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
   const moving=Math.abs(forward)+Math.abs(side)>0;
   if(moving){const len=Math.hypot(forward,side);forward/=len;side/=len;const speed=4.2;const dx=(side*Math.cos(yaw)-forward*Math.sin(yaw))*speed*dt;const dz=(side*Math.sin(yaw)+forward*Math.cos(yaw))*speed*dt;pip.position.x=THREE.MathUtils.clamp(pip.position.x+dx,-24,24);pip.position.z=THREE.MathUtils.clamp(pip.position.z+dz,-24,24);pip.rotation.y=Math.atan2(dx,dz)+Math.PI}
   if(moving)saveClock+=dt;
   const shouldSave=(saveClock>=2||(wasMoving&&!moving))&&(Math.hypot(pip.position.x-lastSavedX,pip.position.z-lastSavedZ)>.2);
   if(shouldSave){const position={x:pip.position.x,z:pip.position.z};saveClock=0;lastSavedX=position.x;lastSavedZ=position.z;fetch(API+"/world/position",{method:"POST",credentials:"include",headers:{"Content-Type":"application/json"},body:JSON.stringify(position)}).catch(()=>{})}
   if(!moving)saveClock=0;wasMoving=moving;
   pip.position.y=moving?Math.abs(Math.sin(performance.now()*.012))*.08:Math.sin(performance.now()*.002)*.035;
   const target=new THREE.Vector3(pip.position.x+Math.sin(yaw)*zoom*.7,5.3,pip.position.z+Math.cos(yaw)*zoom*.7);
   camera.position.lerp(target,.12);camera.lookAt(pip.position.x,1,pip.position.z);
   renderer.render(scene,camera);
  };draw();
  const resize=()=>{camera.aspect=el.clientWidth/el.clientHeight;camera.updateProjectionMatrix();renderer.setSize(el.clientWidth,el.clientHeight)};
  window.addEventListener("resize",resize);
  return()=>{alive=false;cancelAnimationFrame(frame);window.removeEventListener("resize",resize);window.removeEventListener("keydown",down);window.removeEventListener("keyup",up);renderer.domElement.removeEventListener("pointerdown",pointerDown);renderer.domElement.removeEventListener("pointermove",pointerMove);renderer.domElement.removeEventListener("pointerup",pointerUp);renderer.domElement.removeEventListener("pointercancel",pointerUp);renderer.domElement.removeEventListener("wheel",wheel);renderer.dispose();if(el.contains(renderer.domElement))el.removeChild(renderer.domElement)};
 },[]);
 const hold=(direction,on)=>e=>{e.preventDefault();const event=new CustomEvent("pip-control",{detail:{direction,on}});window.dispatchEvent(event)};
 useEffect(()=>{const handler=e=>{if(e.detail.on)touchKeys.add(e.detail.direction);else touchKeys.delete(e.detail.direction)};window.addEventListener("pip-control",handler);return()=>window.removeEventListener("pip-control",handler)},[]);

 return <div className="world"><div className="world-label">🌿 {worldName} <span>WASD / arrows to move · drag to look · scroll to zoom</span></div><div className="canvas" ref={ref}/><div className="world-note"><b>Pip is here</b><small>{worldStatus} · Explore his meadow.</small></div><div className="world-pad" aria-label="Touch movement controls"><button onPointerDown={hold("up",true)} onPointerUp={hold("up",false)} onPointerLeave={hold("up",false)}>↑</button><div><button onPointerDown={hold("left",true)} onPointerUp={hold("left",false)} onPointerLeave={hold("left",false)}>←</button><button onPointerDown={hold("down",true)} onPointerUp={hold("down",false)} onPointerLeave={hold("down",false)}>↓</button><button onPointerDown={hold("right",true)} onPointerUp={hold("right",false)} onPointerLeave={hold("right",false)}>→</button></div></div></div>;
}
