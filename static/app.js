// frontend JS - upload document and ask question using fetch

async function loadDocuments() {
  const res = await fetch("/api/documents");
  const data = await res.json();
  const list = document.getElementById("document-list");
  list.innerHTML = "";
  data.documents.forEach((doc) => {
    const item = document.createElement("li");
    item.textContent = `${doc.name} (${doc.chunk_count} chunks)`;
    list.appendChild(item);
  });
}

document.getElementById("upload-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = document.getElementById("upload-message");
  const formData = new FormData();

  const file = document.getElementById("file-input").files[0];
  const text = document.getElementById("doc-text").value.trim();
  const name = document.getElementById("doc-name").value.trim();

  if (file) {
    formData.append("file", file);
  } else if (text) {
    formData.append("text", text);
    formData.append("name", name || "pasted-text");
  } else {
    message.textContent = "Please choose a file or paste some text first.";
    return;
  }

  message.textContent = "Adding...";
  const res = await fetch("/api/upload", { method: "POST", body: formData });
  const data = await res.json();
  message.textContent = res.ok
    ? `Added "${data.document.name}" with ${data.document.chunk_count} chunks. Now ask your question below.`
    : data.error;

  if (res.ok) {
    document.getElementById("doc-text").value = "";
    loadDocuments();
  }
});

document.getElementById("ask-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = document.getElementById("question").value.trim();
  const message = document.getElementById("ask-message");
  if (!question) {
    message.textContent = "Please type a question.";
    return;
  }

  message.textContent = "Searching in your documents...";
  const res = await fetch("/api/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  const data = await res.json();
  message.textContent = "";

  if (!res.ok) {
    message.textContent = data.error;
    return;
  }

  document.getElementById("answer-box").classList.remove("hidden");
  document.getElementById("answer").textContent = data.answer;
  document.getElementById("engine").textContent =
    data.engine === "gemini" ? "Gemini" : "local search";

  // show source chunks below answer
  const sources = document.getElementById("sources");
  sources.innerHTML = "";
  if (data.sources.length === 0) {
    sources.textContent = "No matching chunks found. Try different words.";
  }
  data.sources.forEach((source) => {
    const box = document.createElement("div");
    box.className = "source";
    const meta = document.createElement("div");
    meta.className = "meta";
    meta.textContent = `${source.document} · chunk ${source.chunk_number} · score ${source.score}`;
    const text = document.createElement("div");
    text.textContent = source.text;
    box.appendChild(meta);
    box.appendChild(text);
    sources.appendChild(box);
  });
});

loadDocuments();
