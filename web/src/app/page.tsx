"use client";

import { redirect } from 'next/navigation';
import { useEffect } from 'react';

export default function HomePage() {
  useEffect(() => {
    // Redirect to dashboard immediately
    window.location.href = '/dashboard';
  }, []);

  // Also use Next.js redirect
  redirect('/dashboard');
  
  return null;
}
