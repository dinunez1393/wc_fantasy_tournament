document.addEventListener("DOMContentLoaded", () => {
    const editButtons = document.querySelectorAll(".edit");

    editButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const row = button.closest(".match-block");
            if (!row) return;

            const predictionsContainer = row.querySelector(".user-predictions");
            if (!predictionsContainer) return;

            const matchId = predictionsContainer.dataset.matchId;
            const isGroupStage = predictionsContainer.dataset.isGroupStage === "true";

            predictionsContainer.innerHTML = buildPredictionInputs(matchId, isGroupStage);

            button.remove();
        });
    });
});

function buildPredictionInputs(matchId, isGroupStage) {
    let html = `
        <span class="score-input">
            <input class="score-input" type="number" name="r1_${matchId}">
            -
            <input class="score-input" type="number" name="r2_${matchId}">
        </span>
    `;

    if (!isGroupStage) {
        html += `
            <span class="score-input">
                <input class="score-input" type="number" name="r1_et_${matchId}" placeholder="E.T.">
                -
                <input class="score-input" type="number" name="r2_et_${matchId}" placeholder="E.T.">
            </span>
            <span class="score-input">
                <input class="score-input" type="number" name="r1_pk_${matchId}" placeholder="P.K.">
                -
                <input class="score-input" type="number" name="r2_pk_${matchId}" placeholder="P.K.">
            </span>
        `;
    }

    return html;
}
