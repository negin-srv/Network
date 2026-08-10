document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".like-form").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            event.preventDefault();
            fetch(form.action, {
                method: "POST",
                headers: {
                    "X-CSRFToken": form.querySelector("[name=csrfmiddlewaretoken]").value
                }
            })
            .then(response => response.json())
            .then(data => {
                console.log(data);
                const button = form.querySelector("button");
                const likesCount = form.nextElementSibling;
                likesCount.innerHTML = `Likes: ${data.likes}`;
                if (data.is_liked) {
                    button.innerHTML = "Unlike";
                } else {
                    button.innerHTML = "Like";
                }
            });
        });
    });

    document.querySelectorAll(".edit-button").forEach(function (button) {
        console.log("Edit buttons found:", document.querySelectorAll(".edit-button").length);
        button.addEventListener("click", function () {
            const postId = button.dataset.postId;
            const post = button.closest(".post");
            const content = post.querySelector(".post-content");
            const textarea = document.createElement("textarea");
            textarea.value = content.textContent;
            const saveButton = document.createElement("button");
            saveButton.type = "button";
            saveButton.innerHTML = "Save";

            saveButton.addEventListener("click", function () {
                const csrfToken = post.querySelector(
                    "[name=csrfmiddlewaretoken]"
                ).value;

                fetch(`/edit/${postId}`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/x-www-form-urlencoded",
                        "X-CSRFToken": csrfToken
                    },
                    body: `content=${encodeURIComponent(textarea.value)}`
                })
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        alert(data.error);
                        return;
                    }
                    content.textContent = data.content;
                    textarea.replaceWith(content);
                    saveButton.replaceWith(button);
                });
            });

            content.replaceWith(textarea);
            button.replaceWith(saveButton);
        });
    });
});