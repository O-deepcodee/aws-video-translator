import { useCallback, useState, useEffect } from 'react'
import { useDropzone } from 'react-dropzone'
import axios from 'axios'
import JobItem from './JobItem'

const steps = [
  'PENDING', 'VALIDATED', 'EXTRACTED', 'DETECTED', 'TRANSCRIBED',
  'TRANSLATED', 'SSML', 'SUBTITLED', 'SPEECH', 'MERGED', 'COMPLETED'
]

export default function UploadDropzone() {
  const [jobs, setJobs] = useState([])
  const onDrop = useCallback(async (acceptedFiles) => {
    const file = acceptedFiles[0]
    const form = new FormData()
    form.append('file', file)
    try {
      const resp = await axios.post('/videos', form, {
        headers: {'Content-Type': 'multipart/form-data'}
      })
      const job = { video_id: resp.data.video_id, status: 'PENDING', download_url: null }
      setJobs(prev => [job, ...prev])
    } catch (err) {
      console.error(err)
    }
  }, [])

  const {getRootProps, getInputProps, isDragActive} = useDropzone({onDrop})

  // Poll statuses for jobs
  useEffect(() => {
    const interval = setInterval(() => {
      jobs.forEach(async (job, idx) => {
        if (job.status !== 'COMPLETED') {
          try {
            const res = await axios.get(`/videos/${job.video_id}/status`)
            const status = res.data.status
            let download_url = job.download_url
            if (status === 'COMPLETED' && !download_url) {
              const dl = await axios.get(`/videos/${job.video_id}/download`)
              download_url = dl.data.download_url
            }
            const updated = {...job, status, download_url}
            setJobs(prev => prev.map(j => j.video_id === job.video_id ? updated : j))
          } catch (e) { console.error(e) }
        }
      })
    }, 5000)
    return () => clearInterval(interval)
  }, [jobs])

  return (
    <div>
      <div {...getRootProps({className: 'dropzone'})}>
        <input {...getInputProps()} />
        {isDragActive ? <p>Drop the files here...</p> : <p>Drag & drop a video file, or click to select</p>}
      </div>
      <ul className="job-list">
        {jobs.map(job => <JobItem key={job.video_id} job={job} steps={steps} />)}
      </ul>
    </div>
  )
}
