import { useState } from "react";
import { sendMessage } from "../utils/api";

export default function DocumentUploader() {
    const [files, setFiles] = useState([])
    const [status, setStatus] = useState("")
    const [loading, setLoading] = useState(false)

    const handleFileChange = (e) => {
        setFiles(Array.from(e.target.files))
    }

    const handleUpload = async () => {
        if (files.length == 0) {
            setStatus("Please select atleast one file.")
            return;
        }

        setLoading(true)
        setStatus("")

        try {
      const texts = await Promise.all(
        files.map(async (file) => await file.text())
      );

      const metadatas = files.map((file) => ({
        filename: file.name,
        uploaded_at: new Date().toISOString(),
      }));

      const data = await ingestDocuments(texts, metadatas);

      if (data.status === "success") {
        setStatus(`✅ ${data.message}`);
      } else {
        setStatus(`❌ Error: ${data.message || "Failed to upload"}`);
      }
    } catch (err) {
      console.error(err);
      setStatus("❌ Something went wrong while uploading.");
    } finally {
      setLoading(false);
      setFiles([]);
    }
  };

    return (
    <div className="max-w-2xl mx-auto mt-8 p-6 bg-white rounded-2xl shadow-md border border-gray-200">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">📄 Upload FAQs or Documents</h2>

      <input
        type="file"
        multiple
        accept=".txt,.md,.pdf"
        onChange={handleFileChange}
        className="block w-full text-sm text-gray-700 border border-gray-300 rounded-lg p-2 mb-4 cursor-pointer"
      />

      <button
        onClick={handleUpload}
        disabled={loading}
        className="bg-blue-600 text-white px-5 py-2 rounded-lg hover:bg-blue-700 transition disabled:opacity-50"
      >
        {loading ? "Uploading..." : "Upload Documents"}
      </button>

      {status && (
        <p
          className={`mt-4 text-sm ${
            status.startsWith("✅")
              ? "text-green-600"
              : status.startsWith("❌")
              ? "text-red-600"
              : "text-gray-700"
          }`}
        >
          {status}
        </p>
      )}
    </div>
  );

}