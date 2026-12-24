function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl p-8 max-w-md w-full text-center">
        <h1 className="text-3xl font-bold text-gray-800 mb-2">
          Tailwind is working! 🎉
        </h1>
        <p className="text-gray-600 mb-6">
          If you can see styled text, colors, and shadows, everything is set up correctly.
        </p>

        <div className="flex gap-3 justify-center">
          <button className="bg-blue-600 hover:bg-blue-700 text-white font-semibold px-4 py-2 rounded-lg transition-colors">
            Primary
          </button>
          <button className="bg-gray-200 hover:bg-gray-300 text-gray-800 font-semibold px-4 py-2 rounded-lg transition-colors">
            Secondary
          </button>
        </div>

        <div className="mt-6 grid grid-cols-3 gap-2">
          <div className="bg-red-500 h-12 rounded"></div>
          <div className="bg-green-500 h-12 rounded"></div>
          <div className="bg-yellow-500 h-12 rounded"></div>
        </div>
      </div>
    </div>
  )
}

export default App
