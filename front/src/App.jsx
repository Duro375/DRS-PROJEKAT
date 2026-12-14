import { useState, useEffect } from 'react'

function App() {
  const [test, setTest] = useState([])

  useEffect(() => {
    fetch("/api/test")
      .then((res) => {
        if (!res.ok) console.error("greskaaaaaaaaaaaaaa")
        return res.json();
      })
      .then((data) => setTest(data.test))
      .catch((err) => console.error(err));
  }, []);

  return (
  <div>
    {test.map((red, i) => (
      <p key={i}>{red}</p>
    ))}
  </div>
  )
}

export default App
