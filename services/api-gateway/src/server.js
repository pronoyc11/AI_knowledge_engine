import express from "express";
import { GlobalError } from "./middleware/GlobalError.js";
import { AppError } from "./error/AppError.js";

const app = express();

const PORT = Number(process.env.PORT ?? 3000);
const AI_SERVICE_URL = process.env.AI_SERVICE_URL ?? "http://127.0.0.1:8000";

app.use(express.json());

app.get("/health", (req, res) => {
  res.status(200).json({
    status: "healthy",
    service: "api-gateway",
  });
});

app.post("/api/analyze", async (req, res, next) => {
  const { text, max_results } = req.body ?? {};

  if (typeof text !== "string" || !text.trim()) {
    return res.status(400).json({
      error: "A non-empty text field is required.",
    });
  }

  try {
    const response = await fetch(`${AI_SERVICE_URL}/analyze`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify({ text, max_results }),
    });
    let result;
    try {
      result = await response.json();
    } catch (error) {
      next(AppError(502, error.message));
    }

    /// I am Checking the upstream HTTP status, because even a 400 or 500 http status code might not be sometimes enough to reject the promise.Only a network failure will reject the promise automatically
    if (response.status >= 400 && response.status <= 499) {
      console.log(response.json());
      return res.status(response.status).json({
        success: false,
        body: result.detail ?? "Bad Request",
      });
    }

    return res.status(response.status).json(result);
  } catch (error) {
    console.error("AI service communication failed:", error);

    return res.status(503).json({
      error: "AI service is currently unavailable.",
    });
  }
});

app.use(GlobalError);
app.listen(PORT, () => {
  console.log(`API Gateway running on port ${PORT}`);
});
