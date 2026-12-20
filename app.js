const form = document.getElementById("reportForm");
const statusBox = document.getElementById("status");
const button = document.getElementById("sendButton");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  statusBox.textContent = "";
  statusBox.className = "";
  button.disabled = true;
  button.textContent = "Отправка…";

  const data = Object.fromEntries(new FormData(form).entries());
  data.arrests = Number(data.arrests);
  data.events = Number(data.events);

  try {
    const response = await fetch("/submit", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(data)
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Ошибка отправки.");
    statusBox.textContent = result.message;
    statusBox.className = "success";
    form.reset();
    form.elements.arrests.value = 0;
    form.elements.events.value = 0;
  } catch (error) {
    statusBox.textContent = error.message || "Не удалось отправить отчёт.";
    statusBox.className = "error";
  } finally {
    button.disabled = false;
    button.textContent = "Отправить отчёт в Discord";
  }
});
