import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
} from "react";
import { io } from "socket.io-client";
import { useSelector } from "react-redux";
import { API_BASE_URL } from "../utils/constants";

const SocketContext = createContext(null);

// eslint-disable-next-line react-refresh/only-export-components
export const useSocket = () => useContext(SocketContext);

export const SocketProvider = ({ children }) => {
  const { user, isAuthenticated } = useSelector((state) => state.auth);
  const socketRef = useRef(null);
  const [isConnected, setIsConnected] = useState(false);
  const userId = user?._id;

  useEffect(() => {
    if (!isAuthenticated || !userId) {
      socketRef.current?.disconnect();
      socketRef.current = null;
      return undefined;
    }

    const socketUrl = API_BASE_URL.replace(/\/api(\/v\d+)?$/, "");
    const socket = io(socketUrl, {
      withCredentials: true,
      transports: ["websocket", "polling"],
      reconnection: true,
      reconnectionAttempts: 5,
      reconnectionDelay: 1000,
    });
    socketRef.current = socket;

    const announceOnline = () => {
      setIsConnected(true);
      socket.emit("user_online", userId);
    };
    const markDisconnected = () => setIsConnected(false);

    socket.on("connect", announceOnline);
    socket.on("reconnect", announceOnline);
    socket.on("disconnect", markDisconnected);
    socket.on("connect_error", markDisconnected);

    return () => {
      socket.off("connect", announceOnline);
      socket.off("reconnect", announceOnline);
      socket.off("disconnect", markDisconnected);
      socket.off("connect_error", markDisconnected);
      socket.disconnect();
      if (socketRef.current === socket) socketRef.current = null;
    };
  }, [isAuthenticated, userId]);

  const emit = useCallback((event, data) => {
    socketRef.current?.emit(event, data);
  }, []);

  const on = useCallback((event, callback) => {
    socketRef.current?.on(event, callback);
  }, []);

  const off = useCallback((event, callback) => {
    socketRef.current?.off(event, callback);
  }, []);

  return (
    <SocketContext.Provider value={{ isConnected, emit, on, off }}>
      {children}
    </SocketContext.Provider>
  );
};

export default SocketContext;
