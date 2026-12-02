import type { NextConfig } from "next";

const config: NextConfig = {
  output: "export",
  trailingSlash: false,
  // Use the TypeScript compiler API when the Next.js CLI integration cannot read --showConfig.
  experimental: { useTypeScriptCli: false },
  basePath: "/taisho-driving-gotemba",
};

export default config;
