import { Layers } from "lucide-react";

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-24 bg-gray-50 text-gray-900">
      <div className="z-10 max-w-5xl w-full items-center justify-center font-mono text-sm flex">
        <div className="flex flex-col items-center gap-4 text-center">
          <Layers className="w-16 h-16 text-blue-600" />
          <h1 className="text-4xl font-bold">HTML5 Banner Convertor</h1>
          <p className="text-lg text-gray-600 max-w-lg">
            Ваш проект ініціалізовано. Ця зона буде використовуватися для попереднього перегляду банерів та взаємодії з AI.
          </p>
        </div>
      </div>
    </main>
  );
}
