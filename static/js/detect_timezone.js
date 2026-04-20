(function() {
    const tz = Intl.DateTimeFormat().resolvedOptions().timeZone;
    fetch("/set_timezone/", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": document.querySelector('[name=csrfmiddlewaretoken]').value
        },
        body: JSON.stringify({ timezone: tz })
    });
})();
