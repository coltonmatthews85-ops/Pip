import * as THREE from "three";
import {toon} from "./look.js";

const mat=color=>toon(color,THREE.DoubleSide);

// Low-poly Pip. Faces -Z, feet at y=0.
export function createPipDragon(){
 const root=new THREE.Group();
 const skin=mat("#7fa36f"),belly=mat("#e3d3a3"),wingMat=mat("#c9825f"),horn=mat("#efe3c2"),dark=mat("#232b24");
 const add=(geo,m,[x,y,z],parent=root,scale)=>{const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);if(scale)o.scale.set(...scale);parent.add(o);return o};
 const gem=(r,d=0)=>new THREE.IcosahedronGeometry(r,d);

 add(gem(.6,1),skin,[0,.8,.05],root,[1,.95,1.2]);
 add(gem(.45),belly,[0,.7,-.32],root,[.9,1.05,.85]);

 const head=new THREE.Group();head.position.set(0,1.5,-.5);root.add(head);
 add(gem(.44),skin,[0,0,0],head);
 add(new THREE.BoxGeometry(.38,.24,.36),skin,[0,-.09,-.42],head);
 for(const s of[-1,1]){
  add(gem(.085),dark,[s*.2,.08,-.37],head);
  add(gem(.025),horn,[s*.18,.11,-.45],head);
  add(gem(.028),dark,[s*.09,-.03,-.61],head);
  add(new THREE.ConeGeometry(.09,.4,4),horn,[s*.2,.45,.08],head).rotation.set(.45,0,-s*.2);
  add(new THREE.ConeGeometry(.12,.3,3),wingMat,[s*.45,.08,.08],head).rotation.z=-s*1.2;
 }
 for(const[y,z]of[[1.38,.14],[1.3,.43],[1.12,.66]])add(new THREE.ConeGeometry(.11,.28,4),horn,[0,y,z]).rotation.x=.55;

 const wingShape=new THREE.Shape([[0,0],[.45,.6],[1.05,.55],[.85,.25],[.9,-.05],[.55,.05],[.4,-.25],[.15,-.05]].map(p=>new THREE.Vector2(...p)));
 const wings=[-1,1].map(s=>{const w=new THREE.Group();w.position.set(s*.42,1.12,.15);w.scale.x=s;root.add(w);add(new THREE.ShapeGeometry(wingShape),wingMat,[0,0,0],w);return w});

 const legs=[[-1,-.3],[1,-.3],[-1,.45],[1,.45]].map(([s,z])=>{const l=new THREE.Group();l.position.set(s*.4,.55,z);root.add(l);add(new THREE.CylinderGeometry(.16,.12,.48,5),skin,[0,-.25,0],l);add(new THREE.BoxGeometry(.28,.13,.36),skin,[0,-.48,-.07],l);return l});

 const tail=[];let joint=root;
 [.26,.2,.15,.1].forEach((r,i)=>{const j=new THREE.Group();j.position.set(0,i?0:.72,i?.34:.65);joint.add(j);add(new THREE.CylinderGeometry(r*.7,r,.42,5),skin,[0,0,.17],j).rotation.x=Math.PI/2;tail.push(j);joint=j});
 add(new THREE.ConeGeometry(.17,.36,4),wingMat,[0,0,.5],joint).rotation.x=Math.PI/2;

 const update=(t,moving)=>{
  const flap=Math.sin(t*(moving?11:2))*(moving?.35:.1);
  wings.forEach((w,i)=>{const s=i?1:-1;w.rotation.set(0,-s*.55,s*(.2+flap))});
  legs.forEach((l,i)=>{l.rotation.x=moving?Math.sin(t*10+(i===0||i===3?0:Math.PI))*.55:0});
  tail.forEach((j,i)=>{j.rotation.y=Math.sin(t*(moving?7:1.8)-i*.7)*.2});
  head.rotation.y=moving?0:Math.sin(t*.6)*.35;
  head.rotation.x=Math.sin(t*1.7)*.05;
 };
 return{root,update};
}
