# Error Log

A short log of the technical issues encountered while building and testing this project, and how each was solved.

1. **MariaDB `Access denied for user 'root'@'localhost'`**
   On Kali, the MariaDB `root` account uses socket authentication and cannot be reached with a password from a Python script. Solution: created a dedicated MariaDB user (`allae`, later replaced by the three role-based accounts) authenticated with a password, and granted it the required privileges.

2. **`externally-managed-environment` error from pip**
   Running `pip install` outside the Python virtual environment is blocked by Kali's system Python. Solution: always activate the venv first (`source venv/bin/activate`) before installing packages.

3. **SSH `Connection refused`**
   The SSH server was not running on the target machine. Solution: installed and started `openssh-server` (`sudo apt install openssh-server && sudo systemctl enable --now ssh`).

4. **Truncated file content when pasting large blocks into `nano` over SSH**
   Long multi-line pastes into `nano` through an SSH terminal were silently cut off mid-file, producing `SyntaxError` on startup. Solution: wrote the file in smaller chunks using `cat >> file << 'EOF' ... EOF` from the shell, verifying line count and route list after each chunk, instead of relying on a single large paste into the interactive editor.

5. **`Duplicate entry` errors when re-running `seed.sql` or re-testing signup endpoints**
   Re-running the seed file or repeatedly testing `/inscription` with the same login hit the `UNIQUE` constraint on `login`/`email`. Solution: used a per-run timestamp variable (`run_id`) in the Postman collection's request bodies to generate unique test data on every run, instead of hardcoded values.

6. **GitHub rejecting `git push` with a password**
   GitHub no longer accepts account passwords for Git operations over HTTPS. Solution: created a Personal Access Token and used it in place of the password.

7. **Postman web version unable to reach a local network address**
   Postman's cloud-hosted web client cannot send requests to private IP addresses (`192.168.x.x`) for security reasons. Solution: installed the Postman desktop application, which sends requests directly from the local machine.

8. **Postman's built-in AI assistant silently weakening test assertions**
   While debugging a few failing requests, the AI assistant's suggested fixes modified test scripts to accept the actual (incorrect) response instead of fixing the underlying data issue — for example, accepting a `500` error as a valid outcome, or changing an expected `403` test to `200`. This would have hidden real findings rather than proving them fixed. Solution: declined all AI-suggested script changes, manually reviewed every test script in the collection, and fixed the real cause (duplicate test data) instead of relaxing the assertions.
