const API_BASE_URL = "http://127.0.0.1:8000";

export async function sendMessage(query, userId = null) {
    try {
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({query, user_id: userId})
        })

        const data = await response.json()
        return data;

    } catch (error) {
        console.error("Error: ", error)
        return {error: "Failed to connect Server"}
    }
}

export async function ingestDocuments(documents, metadatas = []) {
    try {
        const payload = { documents, metadatas };

        const response = await fetch(`${API_BASE_URL}/ingest`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        const data = await response.json();
        return data;
    } catch (error) {
        console.error("Ingest Error:", error);
        return { status: "error", message: "Failed to connect to server" };
    }
}