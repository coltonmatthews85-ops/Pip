import * as THREE from "three";

// Three painted light bands instead of smooth shading.
const bands=new THREE.DataTexture(new Uint8Array([110,180,255]),3,1,THREE.RedFormat);
bands.minFilter=bands.magFilter=THREE.NearestFilter;bands.needsUpdate=true;

// Ordered (Bayer) dither in the darker areas, for a printed storybook feel.
const dither=shader=>{shader.fragmentShader=shader.fragmentShader.replace("#include <dithering_fragment>",`#include <dithering_fragment>
 vec2 cell=mod(floor(gl_FragCoord.xy/2.0),4.0);
 float bayer=mod(cell.x*4.0+cell.y*9.0+mod(cell.x+cell.y,2.0)*6.0,16.0)/16.0;
 float light=dot(gl_FragColor.rgb,vec3(0.299,0.587,0.114));
 if(light<0.5&&bayer>light*2.0)gl_FragColor.rgb*=0.86;`)};

export function toon(color,side=THREE.FrontSide){
 const m=new THREE.MeshToonMaterial({color,gradientMap:bands,side});m.onBeforeCompile=dither;return m;
}

const shade=new THREE.MeshBasicMaterial({color:"#1d4a3a",transparent:true,opacity:.22,depthWrite:false});
shade.userData.outlineParameters={visible:false};
// Soft contact shadow so things sit on the grass.
export function blob(parent,x,z,radius,y=-.06){
 const m=new THREE.Mesh(new THREE.CircleGeometry(radius,20),shade);m.rotation.x=-Math.PI/2;m.position.set(x,y,z);parent.add(m);return m;
}

export function addGrass(scene){
 const geo=new THREE.ConeGeometry(.07,.45,3);geo.translate(0,.2,0);
 const colors=[toon("#6fbf52"),toon("#a9e06f")],tufts=[];
 for(let i=0;i<160;i++){const t=new THREE.Mesh(geo,colors[i%2]);t.position.set(Math.sin(i*12.9)*22,-.08,Math.sin(i*7.3+2)*22);scene.add(t);tufts.push(t)}
 return t=>tufts.forEach((g,i)=>{g.rotation.z=Math.sin(t*1.6+g.position.x*.5+i*.1)*.18});
}
