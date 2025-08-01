import React from 'react'

export default function JobItem({ job, steps }) {
  const idx = steps.indexOf(job.status)
  const pct = Math.round((idx+1)/steps.length * 100)
  return (
    <li className="job-item">
      <span>{job.video_id}</span>
      <div style={{width:'60%'}}> 
        <div style={{background:'#eee',height:'8px',borderRadius:'4px'}}>
          <div style={{width:`${pct}%`,background:'#0070f3',height:'8px',borderRadius:'4px'}} />
        </div>
        <small>{job.status}</small>
      </div>
      {job.download_url && <a href={job.download_url} target="_blank" rel="noreferrer">Download</a>}
    </li>
  )
}
