import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { getProfile, getHealthProfile, type HealthProfile } from '../api';
import { isLoggedIn } from '../utils/auth';

interface UserContextType {
  isAdmin: boolean;
  setIsAdmin: (value: boolean) => void;
  userInfo: {
    id?: number;
    nickname?: string;
    phone?: string;
    email?: string;
    avatar_url?: string;
  } | null;
  healthProfile: HealthProfile | null;
  loading: boolean;
  refreshUser: () => void;
}

const UserContext = createContext<UserContextType | undefined>(undefined);

export const UserProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [isAdmin, setIsAdmin] = useState(false);
  const [userInfo, setUserInfo] = useState<UserContextType['userInfo']>(null);
  const [healthProfile, setHealthProfile] = useState<HealthProfile | null>(null);
  const [loading, setLoading] = useState(true);

  const loadUser = async () => {
    if (!isLoggedIn()) {
      setIsAdmin(false);
      setUserInfo(null);
      setHealthProfile(null);
      setLoading(false);
      return;
    }

    setLoading(true);
    try {
      const res: any = await getProfile();
      const data = res.data || res;
      setIsAdmin(data.is_admin || false);
      setUserInfo({
        id: data.id,
        nickname: data.nickname,
        phone: data.phone,
        email: data.email,
        avatar_url: data.avatar_url,
      });
      
      // 只有普通用户才加载健康档案
      if (!data.is_admin) {
        try {
          const profileRes: any = await getHealthProfile();
          const profileData = profileRes.data || profileRes;
          setHealthProfile(profileData);
        } catch {
          setHealthProfile(null);
        }
      } else {
        setHealthProfile(null);
      }
    } catch {
      setIsAdmin(false);
      setUserInfo(null);
      setHealthProfile(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUser();
  }, []);

  const refreshUser = () => {
    loadUser();
  };

  return (
    <UserContext.Provider value={{ isAdmin, setIsAdmin, userInfo, healthProfile, loading, refreshUser }}>
      {children}
    </UserContext.Provider>
  );
};

export const useUser = () => {
  const context = useContext(UserContext);
  if (context === undefined) {
    throw new Error('useUser must be used within a UserProvider');
  }
  return context;
};
