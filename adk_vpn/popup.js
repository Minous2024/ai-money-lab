const ipNode = document.getElementById("ip");
const statusText = document.getElementById("statusText");
const statusDot = document.getElementById("statusDot");

async function checkIp() {
  ipNode.textContent = "Проверяем…";
  statusText.textContent = "Получаем внешний IP";
  statusDot.classList.remove("ok");
  try {
    const response = await fetch("https://api.ipify.org?format=json", { cache: "no-store" });
    if (!response.ok) throw new Error("IP service unavailable");
    const data = await response.json();
    ipNode.textContent = data.ip || "Не удалось определить";
    statusText.textContent = "IP получен. Само по себе это не подтверждает VPN.";
    statusDot.classList.add("ok");
  } catch (error) {
    ipNode.textContent = "Недоступно";
    statusText.textContent = "Не удалось проверить IP. Проверь интернет.";
  }
}

document.getElementById("refresh").addEventListener("click", checkIp);
document.getElementById("openProton").addEventListener("click", () => {
  chrome.tabs.create({ url: "https://chromewebstore.google.com/search/Proton%20VPN" });
});
checkIp();
