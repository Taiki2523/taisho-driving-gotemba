import config from "../../next.config";

const overviewUrl = `${config.basePath ?? ""}/overview.html`;

export default function HomePage() {
  return (
    <>
      <meta httpEquiv="refresh" content={`0; url=${overviewUrl}`} />
      <main>
        <a href={overviewUrl}>御殿場ドライブのしおりを開く</a>
      </main>
    </>
  );
}
