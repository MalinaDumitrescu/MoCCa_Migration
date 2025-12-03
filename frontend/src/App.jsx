import { useState } from "react";
import { API_BASE_URL } from "./apiConfig";

function App() {
  const [files, setFiles] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [excelPath, setExcelPath] = useState("");

  const handleFileChange = (e) => {
    setFiles(e.target.files);
    setResult(null);
    setError("");
    setExcelPath("");
  };

  const handleUpload = async () => {
    if (!files || files.length === 0) {
      setError("Please select at least one PPT/PPTX file.");
      return;
    }

    const formData = new FormData();
    Array.from(files).forEach((f) => formData.append("files", f));

    setLoading(true);
    setError("");
    setResult(null);
    setExcelPath("");

    try {
      const res = await fetch(`${API_BASE_URL}/process-files`, {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => null);
        const message = errData?.detail || `Request failed with status ${res.status}`;
        throw new Error(message);
      }

      const data = await res.json();
      setResult(data);
      setExcelPath(data.output_excel || "");
    } catch (err) {
      console.error(err);
      setError(err.message || "Something went wrong while processing files.");
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadExcel = async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/download-excel`);
      if (!res.ok) {
        const errData = await res.json().catch(() => null);
        const message = errData?.detail || `Request failed with status ${res.status}`;
        throw new Error(message);
      }

      const data = await res.json();
      // For now, just show the path. You can implement proper file download later.
      setExcelPath(data.excel_path || data.path || "Excel path not returned.");
    } catch (err) {
      console.error(err);
      setError(err.message || "Could not fetch Excel path.");
    }
  };

  return (
    <div style={styles.page}>
      <div style={styles.card}>
        <h1 style={styles.title}>Bosch PPT Product Extractor for MoCCa Migration</h1>
        <p style={styles.subtitle}>
          Upload one or more <strong>.ppt</strong> or <strong>.pptx</strong> files and extract structured product data into Excel.
        </p>

        <div style={styles.section}>
          <input
            type="file"
            multiple
            accept=".ppt,.pptx"
            onChange={handleFileChange}
          />
        </div>

        <div style={styles.section}>
          <button onClick={handleUpload} disabled={loading}>
            {loading ? "Processing..." : "Upload & Process"}
          </button>
        </div>

        {error && (
          <div style={{ ...styles.section, color: "red" }}>
            <strong>Error:</strong> {error}
          </div>
        )}

        {result && (
          <div style={styles.section}>
            <h2>Result</h2>
            <p>Total rows added: {result.total_rows_added}</p>
            <ul>
              {result.files?.map((f) => (
                <li key={f.file}>
                  {f.file}: {f.rows_added} rows
                </li>
              ))}
            </ul>
          </div>
        )}

        <div style={styles.section}>
          <button onClick={handleDownloadExcel} disabled={loading}>
            Show Excel Location
          </button>
          {excelPath && (
            <p style={{ marginTop: "8px", wordBreak: "break-all" }}>
              <strong>Excel path:</strong> {excelPath}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

const styles = {
  page: {
    minHeight: "100vh",
    margin: 0,
    padding: "2rem",
    display: "flex",
    justifyContent: "center",
    alignItems: "center",
    background: "#f3f4f6",
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
  },
  card: {
    background: "#ffffff",
    borderRadius: "12px",
    boxShadow: "0 10px 25px rgba(0,0,0,0.08)",
    padding: "2rem 2.5rem",
    maxWidth: "600px",
    width: "100%",
  },
  title: {
    margin: 0,
    marginBottom: "0.5rem",
  },
  subtitle: {
    marginTop: 0,
    marginBottom: "1.5rem",
    color: "#555",
  },
  section: {
    marginBottom: "1.5rem",
  },
};

export default App;
