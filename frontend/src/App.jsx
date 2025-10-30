import './App.css'
import ChatWindow from "./components/ChatWindow";
import DocumentUploader from "./components/DocumentUploader";


function App() {

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-b from-gray-100 to-gray-300">
      <ChatWindow />
      <DocumentUploader />
    </div>
  )
}

export default App
