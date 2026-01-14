import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { Mic } from 'lucide-react'
import MeetingSetup from './components/MeetingSetup'
import RecordingView from './components/RecordingView'

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
          <div className="container mx-auto px-4 py-4 flex items-center gap-3">
            <div className="w-10 h-10 bg-primary-600 rounded-lg flex items-center justify-center">
              <Mic className="text-white" size={24} />
            </div>
            <h1 className="text-2xl font-bold text-gray-900">SmartNote AI</h1>
          </div>
        </header>

        <main className="container mx-auto px-4 py-8">
          <Routes>
            <Route path="/" element={<Navigate to="/setup" replace />} />
            <Route path="/setup" element={<MeetingSetup />} />
            <Route path="/meeting/:meetingId" element={<RecordingView />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
