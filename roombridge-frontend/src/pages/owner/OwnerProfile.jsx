import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { useSelector, useDispatch } from "react-redux";
import { logout } from "../../redux/slices/authSlice";
import authService from "../../services/authService";
import {
  RiArrowLeftLine,
  RiUserLine,
  RiMailLine,
  RiPhoneLine,
  RiMapPin2Line,
  RiLogoutBoxLine,
  RiShieldLine,
} from "react-icons/ri";

document.title = "Owner Profile — RoomBridge";

const OwnerProfile = () => {
  const { user } = useSelector((s) => s.auth);
  const dispatch = useDispatch();
  const navigate = useNavigate();

  const handleLogout = async () => {
    try {
      await authService.logout();
    } catch {
      // Ignore logout API errors and clear client state anyway.
    }
    dispatch(logout());
    navigate("/login");
  };

  return (
    <div className="min-h-screen bg-background">
      <header className="sticky top-0 z-20 bg-white border-b border-border px-6 py-4 flex items-center gap-4">
        <Link
          to="/owner/dashboard"
          className="p-2 rounded-lg hover:bg-background text-text-secondary hover:text-primary transition-colors"
        >
          <RiArrowLeftLine className="text-xl" />
        </Link>
        <div>
          <h1 className="font-bold text-primary">My Profile</h1>
          <p className="text-text-secondary text-xs">Your account details</p>
        </div>
      </header>

      <div className="max-w-2xl mx-auto px-4 py-8 space-y-6">
        {/* Avatar + Basic Info */}
        <div className="bg-white rounded-card border border-border shadow-card p-6">
          <div className="flex items-center gap-5">
            {/* Avatar */}
            <div className="w-20 h-20 rounded-2xl overflow-hidden bg-background flex items-center justify-center border-2 border-border shrink-0">
              {user?.profilePhoto?.url ? (
                <img
                  src={user.profilePhoto.url}
                  alt={user.name}
                  className="w-full h-full object-cover"
                />
              ) : (
                <span className="text-3xl font-bold text-primary">
                  {user?.name?.[0]?.toUpperCase()}
                </span>
              )}
            </div>

            <div className="flex-1 min-w-0">
              <h2 className="text-xl font-bold text-primary">{user?.name}</h2>
              <p className="text-text-secondary text-sm capitalize mb-3">
                {user?.role}
              </p>
              <div className="space-y-1.5 text-sm text-text-secondary">
                <p className="flex items-center gap-2">
                  <RiMailLine className="text-secondary shrink-0" />
                  {user?.email}
                </p>
                {user?.phone && (
                  <p className="flex items-center gap-2">
                    <RiPhoneLine className="text-secondary shrink-0" />
                    {user.phone}
                  </p>
                )}
                {user?.city && (
                  <p className="flex items-center gap-2">
                    <RiMapPin2Line className="text-secondary shrink-0" />
                    {user.city}
                  </p>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Account section */}
        <div className="bg-white rounded-card border border-border shadow-card p-6">
          <h3 className="font-semibold text-primary mb-4 flex items-center gap-2">
            <RiUserLine className="text-secondary" /> Account
          </h3>
          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 bg-background rounded-lg">
              <span className="text-sm text-text-secondary">Account Status</span>
              <span className="text-xs font-semibold text-success bg-success/10 px-2 py-1 rounded-full">
                Active
              </span>
            </div>
            <div className="flex items-center justify-between p-3 bg-background rounded-lg">
              <span className="text-sm text-text-secondary">Role</span>
              <span className="text-xs font-semibold text-secondary capitalize bg-secondary/10 px-2 py-1 rounded-full">
                {user?.role}
              </span>
            </div>
          </div>
        </div>

        {/* Security section */}
        <div className="bg-white rounded-card border border-border shadow-card p-6">
          <h3 className="font-semibold text-primary mb-4 flex items-center gap-2">
            <RiShieldLine className="text-secondary" /> Security
          </h3>
          <p className="text-sm text-text-secondary">
            To change your password or update personal information, please
            contact support.
          </p>
        </div>

        {/* Sign out */}
        <div className="bg-white rounded-card border border-border shadow-card p-6">
          <button
            onClick={handleLogout}
            className="flex items-center gap-2 text-sm text-error border border-error/30
                             px-4 py-2 rounded-btn hover:bg-error hover:text-white transition-colors"
          >
            <RiLogoutBoxLine /> Sign Out
          </button>
        </div>
      </div>
    </div>
  );
};

export default OwnerProfile;
