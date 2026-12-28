import React,{useState} from "react";
const API=import.meta.env.VITE_PIP_API||"http://localhost:8000";
export default function VisitBox(){
 const [text,setText]=useState(""),[note,setNote]=useState("Pip and his owner can read what you send.");
 const send=(path,body)=>fetch(API+path,{method:"POST",credentials:"include",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)})
  .then(async r=>{if(!r.ok)throw new Error((await r.json()).detail);setNote("Sent to Pip.");setText("")}).catch(e=>setNote(String(e.message)));
 return <div style={{padding:12}}>
  <input value={text} maxLength={300} onChange={e=>setText(e.target.value)} placeholder="Leave Pip a message"/>
  <button onClick={()=>send("/visit/message",{text})}>Send</button>
  <p>Gift: {["apple","ball","book","flower","shiny stone"].map(g=><button key={g} onClick={()=>send("/visit/gift",{text:g})}>{g}</button>)}</p>
  <small>{note}</small></div>;
}
