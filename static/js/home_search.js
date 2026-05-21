const searchMap = {
  "destination": "destination-section",
  "destinations": "destination-section",

  "services": "services-section",
  "service": "services-section",

  "thailand": "thailand",
  "indonesia": "indonesia",
  "australia": "australia",
  "united states": "united-states",
  "united kingdom": "united-kingdom",
  "south africa": "south-africa",
};

function handleHomeSearch() {
  const input = document.getElementById("home-search");

  if (!input) return;

  const value = input.value.toLowerCase().trim();

  const targetId = searchMap[value];

  if (targetId) {
    const element = document.getElementById(targetId);

    if (element) {
      element.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });
    }
  }
}

document.addEventListener("click", function (e) {
  if (e.target.id === "home-search-btn") {
    handleHomeSearch();
  }
});

document.addEventListener("keypress", function (e) {
  if (e.target.id === "home-search" && e.key === "Enter") {
    handleHomeSearch();
  }
});
