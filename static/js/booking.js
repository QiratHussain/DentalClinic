// Booking form: when the patient picks a day, load only the times that are still free.
// Used by ext_booking.html, ortho_booking.html and whi_booking.html.
(function () {
    const form = document.querySelector("form[action='/submit']");
    if (!form) return;
  
    const service = form.querySelector("input[name='service']").value;
    const daySelect = form.querySelector("#daySelect");
    const timeSelect = form.querySelector("#timeSelect");
  
    // Replace everything in the time dropdown with a single, non-selectable message
    function showMessage(text) {
      timeSelect.innerHTML = "";
      const option = document.createElement("option");
      option.value = "";
      option.textContent = text;
      option.selected = true;
      option.disabled = true;
      timeSelect.appendChild(option);
    }
  
    // If the patient changes the day quickly, ignore answers to older requests
    let latestRequest = 0;
  
    daySelect.addEventListener("change", async function () {
      const requestId = ++latestRequest;
      timeSelect.disabled = true;
      showMessage("Loading times...");
  
      try {
        const response = await fetch(
          "/available_times/" + encodeURIComponent(service) + "/" + encodeURIComponent(daySelect.value)
        );
        if (!response.ok) throw new Error("Request failed");
        const times = await response.json();
        if (requestId !== latestRequest) return;
  
        if (times.length === 0) {
          showMessage("No times left on this day - choose another day");
          return; // stays disabled so the form can't be submitted without a time
        }
  
        showMessage("Choose preferred time...");
        times.forEach(function (slot) {
          const option = document.createElement("option");
          option.value = slot.value;
          option.textContent = slot.label;
          timeSelect.appendChild(option);
        });
        timeSelect.disabled = false;
      } catch (error) {
        if (requestId !== latestRequest) return;
        showMessage("Could not load times - please try again");
      }
    });
  })();