import React,{useEffect,useState} from "react";
import {Compass,House,BookOpen,Sparkles,FolderKanban,Wallet,Settings} from "lucide-react";
import World from "./World.jsx";
const API=import.meta.env.VITE_PIP_API||"http://localhost:8000";
export default function App(){
 const [page,setPage]=useState("World"),[profile,setProfile]=useState({stage:"Hatchling",location:"Meadow",coins:100,interests:[]}),[feed,setFeed]=useState([]),[online,setOnline]=useState(false);
 useEffect(()=>{let active=true;async function load(){try{const [p,a]=await Promise.all([fetch(API+"/profile"),fetch(API+"/activity")]);if(!p.ok||!a.ok)throw Error();const pd=await p.json(),ad=await a.json();if(active){setProfile(pd);setFeed(ad);setOnline(true)}}catch{if(active)setOnline(false)}}load();const t=setInterval(load,10000);return()=>{active=false;clearInterval(t)}},[]);
 const nav=[["World",Compass],["Home",House],["Journal",BookOpen],["Interests",Sparkles],["Projects",FolderKanban],["Economy",Wallet],["Settings",Settings]];
 return <div className="app"><aside><div className="brand">🐉 <b>Pip's world</b></div><div className="creature"><strong>Pip</strong><small>{profile.stage} · {profile.location}</small></div>{nav.map(([n,I])=><button key={n} className={page===n?"selected":""} onClick={()=>setPage(n)}><I size={16}/>{n}</button>)}<small className="foot">Pip foundation · 0.1.0</small></aside><main><header><div><small>A SMALL WORLD, GROWING</small><h1>{page==="World"?"Pip's world":page}</h1></div><span>{online?"● Connected":"● Preview mode"}　✦ {profile.coins} coins</span></header>
 {page==="World"? <><h3>A little meadow to call home.</h3><p className="muted">A walkable beginning. Pip's world will grow as the project develops.</p><World/></>:
 page==="Journal"?<article><h3>Recent happenings</h3>{feed.length?feed.map(x=><p key={x.id}><b>{x.title}</b><br/><span className="muted">{x.detail}</span></p>):<p className="muted">Pip's journal is waiting for its first real entry.</p>}</article>:
 page==="Interests"?<article><h3>Things Pip is curious about</h3>{profile.interests?.join(" · ")||"His interests will grow from his own discoveries."}</article>:
 page==="Economy"?<article><h3>Pip's wallet</h3><h1>{profile.coins} virtual coins</h1><p className="muted">Real earnings and purchases will require supervised payment integration.</p></article>:
 <article><h3>{page==="Home"?"Hello, Pip.":page==="Projects"?"Pip's projects":"Protected settings"}</h3><p className="muted">{page==="Settings"?"Core identity, credentials, spending limits and permission boundaries stay protected.":"This area will become part of Pip's persistent life as development continues."}</p></article>}
 <footer>Made for Pip, one little step at a time. · Not yet connected to live AI or external accounts.</footer></main></div>
}