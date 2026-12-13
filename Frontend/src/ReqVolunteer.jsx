import React, { useState } from 'react'

function ReqVolunteer() {

    const [pass,setPass] = useState('')
    const [title,setTitle] = useState('')
    const [club,setClub] = useState('')
    const [msg,setMsg] = useState('')

    const updateEvent = async (st) => {
  try {
    console.log(title,pass,st,club)
    const response = await fetch(`http://localhost:8000/events?event=${encodeURIComponent(title)}&club=${encodeURIComponent(club)}&password=${encodeURIComponent(pass)}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        "need_volunteers":st,
        "desc_volunteer":msg
      }),
    });

    console.log(response)
      // throw new Error(`HTTP error! status: ${response.status}`);
      if(response.status == 200){
        alert("Successfull")
      }
      if(response.status == 400 || response.status == 403){
        alert("Access Denied")
      }

    const data = await response.json();
    console.log('Success:', data);
  } catch (error) {
    console.error('Error:', error);
  }
};


  return (
    <div>
        <section className="text-gray-400 bg-slate-950 body-font relative min-h-screen">
  <div className="container px-5 py-24 mx-auto">
    <div className="flex flex-col text-center w-full mb-12">
      <h1 className="sm:text-3xl text-2xl font-medium title-font mb-4 text-white">Demand Volunteer</h1>
      <p className="lg:w-2/3 mx-auto leading-relaxed text-base">Whatever cardigan tote bag tumblr hexagon brooklyn asymmetrical gentrify.</p>
    </div>
    <div className="lg:w-1/2 md:w-2/3 mx-auto">
      <div className="flex flex-wrap -m-2">
        <div className="p-2 w-1/2">
          <div className="relative">
            <label for="name" className="leading-7 text-sm text-gray-400">Event</label>
            <input value={title} onChange={(e)=>{setTitle(e.target.value)}} type="text" id="name" name="name" className="w-full bg-gray-800 bg-opacity-40 rounded border border-gray-700 focus:border-green-500 focus:bg-gray-900 focus:ring-2 focus:ring-green-900 text-base outline-none text-gray-100 py-1 px-3 leading-8 transition-colors duration-200 ease-in-out"/>
          </div>
        </div>
        <div className="p-2 w-1/2">
          <div className="relative">
            <label for="name" className="leading-7 text-sm text-gray-400">club</label>
            <input value={club} onChange={(e)=>{setClub(e.target.value)}} type="text" id="name" name="name" className="w-full bg-gray-800 bg-opacity-40 rounded border border-gray-700 focus:border-green-500 focus:bg-gray-900 focus:ring-2 focus:ring-green-900 text-base outline-none text-gray-100 py-1 px-3 leading-8 transition-colors duration-200 ease-in-out"/>
          </div>
        </div>
        <div className="p-2 w-1/2">
          <div className="relative">
            <label for="pass" className="leading-7 text-sm text-gray-400">Password</label>
            <input value={pass} onChange={(e)=>{setPass(e.target.value)}} type="password" id="pass" name="pass" className="w-full bg-gray-800 bg-opacity-40 rounded border border-gray-700 focus:border-green-500 focus:bg-gray-900 focus:ring-2 focus:ring-green-900 text-base outline-none text-gray-100 py-1 px-3 leading-8 transition-colors duration-200 ease-in-out"/>
          </div>
        </div>
        <div className="p-2 w-1/2">
          <div className="relative">
            <label for="tex" className="leading-7 text-sm text-gray-400">Mesage</label>
            <textarea value={msg} onChange={(e)=>{setMsg(e.target.value)}} type="text" id="tex" name="tex" className="w-full bg-gray-800 bg-opacity-40 rounded border border-gray-700 focus:border-green-500 focus:bg-gray-900 focus:ring-2 focus:ring-green-900 text-base outline-none text-gray-100 py-1 px-3 leading-8 transition-colors duration-200 ease-in-out"/>
          </div>
        </div>
        <div className="p-2 w-full">
          <button className="flex mx-auto my-2 text-white bg-green-500 border-0 py-2 px-8 focus:outline-none hover:bg-green-600 rounded text-lg" onClick={()=>{updateEvent(true)}}>Demand</button>
          <button className="flex mx-auto my-2 text-white bg-green-500 border-0 py-2 px-8 focus:outline-none hover:bg-green-600 rounded text-lg" onClick={()=>{updateEvent(false)}}>Stop Demand</button>
        </div>
        <div className="p-2 w-full pt-8 mt-8 border-t border-gray-800 text-center">
          <a className="text-green-400">example@email.com</a>
          <p className="leading-normal my-5">49 Smith St.
            <br/>Saint Cloud, MN 56301
          </p>
          
        </div>
      </div>
    </div>
  </div>
</section>
    </div>
  )
}

export default ReqVolunteer