import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import toast from "react-hot-toast";
import axios from "axios";
import { getUser } from "../utils/auth.js";
import { RefreshCw } from "lucide-react";

export default function AdminPanel() {
  const [pendingRequests, setPendingRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchPendingRequests();
  }, []);

  const fetchPendingRequests = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get("http://localhost:5000/api/v1/override/admin/pending-resets", {
        headers: {
          "x-admin-token": "hackathon-admin-reset"
        }
      });
      setPendingRequests(response.data);
      setLoading(false);
    } catch (error) {
      console.error("Error fetching pending requests:", error);
      const errorMsg = error.response?.data?.detail || error.message || "Unknown error";
      setError(errorMsg);
      toast.error(`Failed to load pending requests: ${errorMsg}`);
      setLoading(false);
    }
  };

  const handleApprove = async (userEmail) => {
    setProcessing(userEmail);
    try {
      const response = await axios.post("http://localhost:5000/api/v1/override/admin/reset", {
        user_email: userEmail,
        admin_note: "Approved via admin panel"
      }, {
        headers: {
          "x-admin-token": "hackathon-admin-reset"
        }
      });
      
      if (response.status === 200) {
        toast.success(`Reset approved for ${userEmail}`);
        // Remove the approved user from the list
        setPendingRequests(pendingRequests.filter(r => r.user_email !== userEmail));
      } else {
        toast.error("Unexpected response from server");
      }
    } catch (error) {
      console.error("Error approving reset:", error);
      const errorMsg = error.response?.data?.detail || error.message || "Unknown error";
      toast.error(`Failed to approve reset: ${errorMsg}`);
    } finally {
      setProcessing(null);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-black text-white flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p>Loading pending requests...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-black text-white p-8">
      <div className="max-w-4xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className="flex justify-between items-center mb-8">
            <h1 className="text-4xl font-bold">Admin Panel</h1>
            <button
              onClick={fetchPendingRequests}
              disabled={loading}
              className="flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 rounded-lg font-semibold transition-colors"
            >
              <RefreshCw size={18} className={loading ? "animate-spin" : ""} />
              Refresh
            </button>
          </div>
          <p className="text-white/70 text-center mb-8">
            Manage user reset requests for override access
          </p>

          {error && (
            <div className="mb-6 p-4 bg-red-900/20 border border-red-500/50 rounded-lg">
              <p className="text-red-400 text-center mb-3">{error}</p>
              <button
                onClick={fetchPendingRequests}
                className="w-full px-4 py-2 bg-red-600 hover:bg-red-700 rounded-lg font-semibold transition-colors"
              >
                Retry
              </button>
            </div>
          )}

          {pendingRequests.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-white/50 text-lg">No pending reset requests</p>
            </div>
          ) : (
            <div className="space-y-4">
              {pendingRequests.map((request) => (
                <motion.div
                  key={request.user_email}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="bg-white/5 rounded-lg p-6 border border-white/10"
                >
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="text-xl font-semibold text-blue-300">
                        {request.user_name || "Unknown User"}
                      </h3>
                      <p className="text-white/70">{request.user_email}</p>
                      {request.reset_request_reason && (
                        <p className="text-white/50 mt-2">
                          Reason: {request.reset_request_reason}
                        </p>
                      )}
                      {request.last_override_at && (
                        <p className="text-white/50 text-sm">
                          Last override: {new Date(request.last_override_at).toLocaleString()}
                        </p>
                      )}
                    </div>
                    <button
                      onClick={() => handleApprove(request.user_email)}
                      disabled={processing === request.user_email}
                      className="px-6 py-2 bg-green-600 hover:bg-green-700 disabled:bg-gray-600 rounded-lg font-semibold transition-colors"
                    >
                      {processing === request.user_email ? "Processing..." : "Approve Reset"}
                    </button>
                  </div>
                </motion.div>
              ))}
            </div>
          )}
        </motion.div>
      </div>
    </div>
  );
}