'use client'
import Image from 'next/image'
import React, { useState } from 'react'
import { useRouter } from 'next/navigation'
import {motion} from "framer-motion"
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';

const HeroSection = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const router = useRouter();

  const handleSearch = () => {
    if (searchQuery.trim()) {
      router.push(`/search?search=${encodeURIComponent(searchQuery.trim())}`);
    } else {
      router.push('/search');
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  return (
    <div className='relative h-screen'>
     <Image
        src="/landing-splash.jpg"
        alt="RentFinely Rental Platform HerovSection"
        fill
        className='object-cover object-center'
        priority
     />
     <div className="absolute inset-0 bg-black bg-opacity-60">
        <motion.div
            initial={{opacity:0, y:20}}
            animate={{opacity: 1, y: 0}}
            transition={{duration: 0.8}}
            className='absolute top-1/3 transform -translate-x-1/2 -translate-y-1/2 text-center w-full'
        
        >
            <div className="max-w-4xl mx-auto px-16 sm:px-12">
                <h1 className='text-5xl font-bold text-white mb-4' >Start your journey of finding a perfect place</h1>
                <p className="text-xl text-white mb-8">
                    Explore the wide range of properties tailored to fit your lifestyle and needs
                </p>
                <div className='flex justify-center'>
                  <Input
                    type='text'
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    onKeyPress={handleKeyPress}
                    placeholder='Search by city, address or neighborhood'
                    className='w-full max-w-lg rounded-none rounded-l-xl border-none bg-white h-12'
                  />
                  <Button
                    onClick={handleSearch}
                    className='bg-secondary-500 text-white rounded-none rounded-r-xl border-none hover:bg-secondary-600 h-12'
                  >
                    Search
                  </Button>

                  
                  
                 

                </div>
            </div> 

        </motion.div>
     </div>
    </div>
  );
};

export default HeroSection;
