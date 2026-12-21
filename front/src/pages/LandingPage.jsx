
export default function LandingPage() {
  return (
  <div className="landing-page">

    <section className="hero">
      <div className="container hero__inner">
        <h1 className="hero__title">Find the trail. Share the climb.</h1>
        <p className="hero__lead">
          Discover hiking trails across the mountains you love, log every ascent,
          and know what the weather is doing at the summit before you set out.
        </p>
      </div>
    </section>

    <section className="features container">

      <article className="card card--wide" id="discover">
        <h2 className="card__title">Discover trails</h2>
        <p>
          Browse trails from Stara Planina to Kopaonik, Tara, Zlatibor and beyond.
          Each trail page gives you what you need to plan the day:
        </p>
        <ul className="checklist">
          <li>Length, total ascent and the elevation of the highest point</li>
          <li>Difficulty, estimated duration and recommended group size</li>
          <li>Best season and the best time of day to start</li>
          <li>Required gear and a section-by-section description of the route</li>
          <li>Photos, plus handy tags such as marked trail, water source, mountain hut, kid-friendly and pets allowed</li>
        </ul>
      </article>

      <article className="card" id="conditions">
        <h2 className="card__title">Know the summit conditions</h2>
        <p>
          Every trail shows the current weather at its highest point: temperature,
          wind, precipitation and visibility, plus a three-day forecast. You see
          what the top looks like, not just the valley.
        </p>
      </article>

      <article className="card" id="alerts">
        <h2 className="card__title">Stay ahead of bad weather</h2>
        <p>
          Follow a trail and we'll warn you if a storm, strong wind or heavy rain
          is forecast for the next 24 hours. Alerts reach you instantly, and they
          wait in your notifications if you're not online.
        </p>
      </article>

      <article className="card" id="journal">
        <h2 className="card__title">Keep your own hiking journal</h2>
        <p>
          Log every crossing with the date, time, distance covered, weather
          conditions and an optional photo. Your journal is yours to view, edit
          and delete. Each trail page also lists everyone's crossings and shows
          the fastest time on that route.
        </p>
      </article>

      <article className="card" id="community">
        <h2 className="card__title">Join the community</h2>
        <ul className="checklist">
          <li><strong>Rate</strong> trails from one to five stars</li>
          <li><strong>Comment</strong> your thoughts and a photo from the trail</li>
          <li><strong>Save favorites</strong> to build your own list of must-do hikes</li>
        </ul>
      </article>

      <article className="card" id="share">
        <h2 className="card__title">Share your own routes</h2>
        <p>
          Have a route worth sharing? Request author status and publish your
          trails with full details, photos and route descriptions. You can edit
          or remove your trails at any time. Authors get an email whenever
          someone comments on one of their trails.
        </p>
      </article>

      <article className="card" id="authors">
        <h2 className="card__title">Meet the authors</h2>
        <p>
          Every author has a public profile showing when they joined, how many
          trails they've published, their average rating, the highest peak
          they've climbed and all their trails in one place.
        </p>
      </article>
    </section>

  </div>
  );
}
