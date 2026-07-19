from backend.app.models import User


class TestUserModel:
    def test_password_is_hashed_not_stored_plaintext(self, db):
        user = User(username="u1", email="u1@x.com", accessibility_options={})
        user.set_password("Secret123")
        assert user.password_hash != "Secret123"
        assert user.check_password("Secret123") is True
        assert user.check_password("WrongPassword") is False

    def test_serialization_excludes_password_hash(self, db):
        user = User(username="u2", email="u2@x.com", accessibility_options={})
        user.set_password("Secret123")
        assert "password_hash" not in user.to_dict()

    def test_invalid_role_rejected(self, db):
        import pytest
        with pytest.raises(ValueError):
            User(username="u3", email="u3@x.com", role="superuser", accessibility_options={})

    def test_lockout_after_threshold_failed_attempts(self, db):
        user = User(username="u4", email="u4@x.com", accessibility_options={})
        user.set_password("Secret123")
        db.session.add(user)
        db.session.commit()

        for _ in range(User.LOCKOUT_THRESHOLD - 1):
            user.register_failed_login()
        assert user.is_locked() is False  # not yet at threshold

        user.register_failed_login()  # this one crosses the threshold
        assert user.is_locked() is True

    def test_successful_login_resets_lockout_state(self, db):
        user = User(username="u5", email="u5@x.com", accessibility_options={})
        user.set_password("Secret123")
        db.session.add(user)
        db.session.commit()  # column defaults (failed_login_attempts=0) apply on flush, not construction

        for _ in range(3):
            user.register_failed_login()
        user.register_successful_login()
        assert user.failed_login_attempts == 0
        assert user.locked_until is None
        assert user.is_locked() is False
