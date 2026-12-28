const origin = (process.env.RAILWAY_API_ORIGIN || "").trim().replace(/\/$/, "");
if (!/^https:\/\/[a-z0-9-]+\.up\.railway\.app$/.test(origin)) {
  throw new Error("Set RAILWAY_API_ORIGIN to the HTTPS Railway service origin");
}

export const config = {
  buildCommand: "npm run build",
  outputDirectory: "dist/frontend",
  rewrites: [
    { source: "/api/:path*", destination: origin + "/api/:path*" },
    { source: "/(.*)", destination: "/index.html" },
  ],
};
