</body>
<!-- JS here -->
</html>

<script>
document.addEventListener("DOMContentLoaded", function() {

    let form = document.querySelector("form");
    
<script src="{{ url_for('static', filename='js/script.js') }}"></script>

    if (form) {
        form.addEventListener("submit", function(e) {

            let email = document.querySelector("input[name='email']").value;

            let pattern = /^[^ ]+@[^ ]+\.[a-z]{2,}$/;

            if (!pattern.test(email)) {
                alert("Enter valid email format!");
                e.preventDefault();
            }

        });
    }

});
</script>